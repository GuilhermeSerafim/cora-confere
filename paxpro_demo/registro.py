"""Registro local de intenções de gravação e verificações no PaxPro."""
from collections.abc import Iterator
from contextlib import closing, contextmanager
from dataclasses import dataclass
from datetime import date, datetime
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sqlite3
from typing import BinaryIO, TYPE_CHECKING
import unicodedata

if os.name == 'nt':
    import msvcrt
else:
    import fcntl

if TYPE_CHECKING:
    from .paxpro import Revisao


_FASES_CANCELAMENTO = ('remover_viajante', 'cancelar_item', 'salvar_final')


@dataclass(frozen=True)
class Pendencia:
    id: int
    chave: str
    operacao: str
    revisao: str
    referencia: str
    digest: str
    etapa: str
    numero: str | None
    versao: int
    fase: str | None = None
    titulo_hash: str | None = None
    alvo_hash: str | None = None
    navegacoes: int = 0
    financeiro_cliente: str | None = None
    financeiro_fornecedor: str | None = None
    retorno_final: str | None = None


def _texto(valor: str | None) -> str:
    return ' '.join(unicodedata.normalize('NFC', valor or '').split()).casefold()


def _hash(valores: object) -> str:
    canonico = json.dumps(valores, sort_keys=True, ensure_ascii=False, separators=(',', ':'))
    return sha256(canonico.encode('utf-8')).hexdigest()


def chave_operacao(conta: str, referencia: str) -> str:
    """Deriva a chave da agência e da referência, sem gravar o nome da agência."""
    if not conta.strip() or not referencia.strip():
        raise ValueError('A chave exige conta e referência de busca.')
    return _hash([_texto(conta), unicodedata.normalize('NFC', referencia.strip()).casefold()])


def digest_revisao(revisao: 'Revisao', *, antes_de_gravar: bool = False) -> str:
    """Compara a ficha com os valores aprovados, incluindo o comprador previsto."""
    comprador = revisao.comprador_exibido
    if antes_de_gravar and revisao.comprador_apos_gravar is not None:
        pessoa = revisao.comprador_apos_gravar
        comprador = f'{pessoa.nome} {pessoa.sobrenome or ""}'
    itens = []
    for item in revisao.dados.itens:
        itens.append({
            'fornecedor': _texto(item.fornecedor), 'hotel': _texto(item.hotel),
            'localizador': _texto(item.localizador), 'acomodacao': _texto(item.acomodacao),
            'categoria': _texto(item.categoria), 'regime': _texto(item.regime),
            'emissao': item.emissao.isoformat() if item.emissao else None,
            'entrada': item.entrada.isoformat() if item.entrada else None,
            'saida': item.saida.isoformat() if item.saida else None,
            'viajantes': [(_texto(p.nome), _texto(p.sobrenome)) for p in item.viajantes],
            'tarifa_centavos': item.tarifa_centavos,
        })
    data_venda = revisao.data_venda.strip()
    if data_venda:
        if '/' in data_venda:
            data_venda = datetime.strptime(data_venda, '%d/%m/%Y').date().isoformat()
        else:
            data_venda = date.fromisoformat(data_venda).isoformat()
    return _hash({
        'formato': 1, 'itens': itens, 'comprador': _texto(comprador),
        'titulo': _texto(revisao.titulo), 'diarias': revisao.diarias, 'moeda': _texto(revisao.moeda),
        'bruto_centavos': revisao.bruto_centavos, 'liquido_centavos': revisao.liquido_centavos,
        'taxas_centavos': revisao.taxas_centavos, 'desconto_centavos': revisao.desconto_centavos,
        'adicional_centavos': revisao.adicional_centavos, 'tarifa_total_centavos': revisao.tarifa_total_centavos,
        'data_venda': data_venda, 'consultor': _texto(revisao.consultor),
    })


class Registro:
    """Cada intenção tem uma trava entre processos e um estado durável no SQLite."""

    def __init__(self, caminho: str | Path | None = None):
        if caminho is None:
            caminho = Path(os.environ['LOCALAPPDATA']) / 'PaxProDemo' / 'registro.sqlite3'
        self.caminho = Path(caminho).resolve()
        self.caminho.parent.mkdir(parents=True, exist_ok=True)
        self._posses: dict[tuple[str, str], tuple[int, BinaryIO]] = {}
        with self._sessao(escrita=True) as db:
            db.execute('''CREATE TABLE IF NOT EXISTS intencoes (
                id INTEGER PRIMARY KEY,
                chave TEXT NOT NULL,
                operacao TEXT NOT NULL CHECK (operacao IN ('criar', 'cancelar')),
                revisao TEXT NOT NULL,
                referencia TEXT NOT NULL,
                digest TEXT NOT NULL,
                etapa TEXT NOT NULL CHECK (etapa IN ('iniciada', 'incerta', 'concluida')),
                numero TEXT,
                versao INTEGER NOT NULL DEFAULT 0,
                fase TEXT CHECK (fase IN ('remover_viajante', 'cancelar_item', 'salvar_final')),
                UNIQUE (chave, operacao, revisao)
            )''')
            db.execute('''CREATE TABLE IF NOT EXISTS revisoes_retiradas (
                chave TEXT NOT NULL, revisao TEXT NOT NULL, PRIMARY KEY (chave, revisao)
            )''')
            colunas = db.execute('PRAGMA table_info(intencoes)').fetchall()
            if all(coluna['name'] != 'fase' for coluna in colunas):
                db.execute('''ALTER TABLE intencoes ADD COLUMN fase TEXT
                              CHECK (fase IN ('remover_viajante', 'cancelar_item', 'salvar_final'))''')
                # Uma pendência antiga pode já ter enviado o salvamento final.
                db.execute('''UPDATE intencoes SET fase = 'salvar_final', versao = versao + 1
                              WHERE operacao = 'cancelar' AND etapa <> 'concluida' ''')
            db.execute('''CREATE UNIQUE INDEX IF NOT EXISTS intencoes_ativas
                          ON intencoes(chave, operacao) WHERE etapa <> 'concluida' ''')
            nomes = {c['name'] for c in colunas}
            for nome, tipo in [('titulo_hash', 'TEXT'), ('alvo_hash', 'TEXT'),
                               ('financeiro_cliente', 'TEXT'), ('financeiro_fornecedor', 'TEXT'),
                               ('retorno_final', 'TEXT'),
                               ('navegacoes', 'INTEGER NOT NULL DEFAULT 0')]:
                if nome not in nomes:
                    db.execute(f'ALTER TABLE intencoes ADD COLUMN {nome} {tipo}')

    @contextmanager
    def _sessao(self, *, escrita: bool = False) -> Iterator[sqlite3.Connection]:
        with closing(sqlite3.connect(self.caminho, timeout=10)) as db, db:
            db.row_factory = sqlite3.Row
            if escrita:
                db.execute('BEGIN IMMEDIATE')
            yield db

    def _travar(self, chave: str, operacao: str) -> BinaryIO | None:
        # O arquivo vazio permanece para que processos concorrentes usem a mesma trava.
        arquivo = self.caminho.with_name(f'{self.caminho.name}.{_hash([chave, operacao])}.lock')
        trava = arquivo.open('a+b')
        trava.seek(0)
        try:
            if os.name == 'nt':
                msvcrt.locking(trava.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                fcntl.flock(trava.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as erro:
            trava.close()
            if isinstance(erro, (BlockingIOError, PermissionError)) or erro.errno == 13:
                return None
            raise
        return trava

    def _concluida(self, db, chave: str, operacao: str) -> sqlite3.Row | None:
        return db.execute('''SELECT * FROM intencoes
                             WHERE chave = ? AND operacao = ? AND etapa = 'concluida'
                             ORDER BY id DESC LIMIT 1''', (chave, operacao)).fetchone()

    def ultima_concluida(self, chave: str, operacao: str) -> Pendencia | None:
        with self._sessao() as db:
            linha = self._concluida(db, chave, operacao)
        return Pendencia(**linha) if linha else None

    def iniciar(self, chave: str, operacao: str, revisao: str, *, referencia: str,
                digest: str, apos: int | None = None, titulo_hash: str | None = None,
                alvo_hash: str | None = None) -> bool:
        """Persiste a intenção antes de qualquer ação que possa gravar no PaxPro."""
        if not chave.strip() or not revisao.strip() or not referencia.strip():
            raise ValueError('A intenção exige chave, revisão e referência.')
        if operacao not in ('criar', 'cancelar') or not re.fullmatch(r'[0-9a-f]{64}', digest):
            raise ValueError('Operação ou hash da revisão inválido.')
        if any(v is not None and not re.fullmatch(r'[0-9a-f]{64}', v) for v in (titulo_hash, alvo_hash)):
            raise ValueError('Identidade de cancelamento inválida.')
        if operacao == 'criar' and alvo_hash is not None:
            raise ValueError('A identidade da criação depende da ficha reaberta.')
        referencia = referencia.strip()
        numero = referencia if operacao == 'cancelar' else None
        if numero is not None and not re.fullmatch(r'[0-9]+', numero):
            raise ValueError('O cancelamento exige o número da venda.')
        if (chave, operacao) in self._posses:
            return False
        trava = self._travar(chave, operacao)
        if trava is None:
            return False
        try:
            with self._sessao(escrita=True) as db:
                anterior = self._concluida(db, chave, operacao)
                if apos != (anterior['id'] if anterior else None) or (anterior and operacao == 'cancelar'):
                    return False
                if db.execute(
                    'SELECT 1 FROM revisoes_retiradas WHERE chave = ? AND revisao = ?', (chave, revisao),
                ).fetchone():
                    return False
                repetida = db.execute('''SELECT 1 FROM intencoes
                                         WHERE chave = ? AND operacao = ? AND digest = ?''',
                                      (chave, operacao, digest)).fetchone()
                if repetida:
                    return False
                insercao = db.execute('''INSERT INTO intencoes
                                         (chave, operacao, revisao, referencia, digest, etapa, numero, titulo_hash, alvo_hash)
                                         VALUES (?, ?, ?, ?, ?, 'iniciada', ?, ?, ?) ON CONFLICT DO NOTHING''',
                                      (chave, operacao, revisao, referencia, digest, numero, titulo_hash, alvo_hash))
                if insercao.rowcount == 0:
                    return False
                identificador = insercao.lastrowid
            self._posses[chave, operacao] = (identificador, trava)
            return True
        finally:
            if (chave, operacao) not in self._posses:
                trava.close()

    def retirar_criacao_nao_enviada(self, chave: str, revisao: str) -> None:
        """Invalida a aprovação quando o titular original comprova falha anterior ao clique."""
        par = chave, 'criar'
        posse = self._posses.get(par)
        if posse is None:
            raise ValueError('A retirada exige a posse original da criação.')
        identificador, trava = posse
        with self._sessao(escrita=True) as db:
            retirada = db.execute('''DELETE FROM intencoes WHERE id = ? AND chave = ? AND revisao = ?
                AND operacao = 'criar' AND etapa = 'iniciada' AND numero IS NULL AND versao = 0''',
                (identificador, chave, revisao))
            if retirada.rowcount != 1:
                raise ValueError('Somente uma intenção nova e ainda não enviada pode ser retirada.')
            db.execute('INSERT INTO revisoes_retiradas (chave, revisao) VALUES (?, ?)', (chave, revisao))
        del self._posses[par]
        trava.close()

    def pendentes(self) -> list[Pendencia]:
        with self._sessao() as db:
            linhas = db.execute("SELECT * FROM intencoes WHERE etapa <> 'concluida' ORDER BY id").fetchall()
        return [Pendencia(**linha) for linha in linhas]

    def retirar_cancelamento_bloqueado(self, chave: str) -> bool:
        """Consome a aprovação só quando o diário comprova bloqueio antes de qualquer escrita."""
        par = chave, 'cancelar'
        identificador, trava = self._posses[par]
        with self._sessao(escrita=True) as db:
            retirada = db.execute('''DELETE FROM intencoes WHERE id=? AND chave=? AND operacao='cancelar'
                AND etapa <> 'concluida' AND navegacoes=0 AND fase IS NULL AND retorno_final IS NULL
                AND 'bloqueado' IN (financeiro_cliente, financeiro_fornecedor) RETURNING revisao''',
                (identificador, chave)).fetchone()
            if retirada is None:
                return False
            db.execute('INSERT INTO revisoes_retiradas (chave, revisao) VALUES (?, ?)', (chave, retirada['revisao']))
        del self._posses[par]
        trava.close()
        return True

    def reivindicar(self, pendencia: Pendencia) -> bool:
        """Reserva a retomada para um único processo. Releia a ficha antes de agir."""
        return self._reivindicar(pendencia, somente_conferencia=False)

    def _reivindicar(self, pendencia: Pendencia, *, somente_conferencia: bool) -> bool:
        chave = (pendencia.chave, pendencia.operacao)
        if chave in self._posses:
            return False
        trava = self._travar(*chave)
        if trava is None:
            return False
        try:
            with self._sessao(escrita=True) as db:
                mudou = db.execute('''UPDATE intencoes SET versao = versao + 1
                    WHERE id = ? AND chave = ? AND operacao = ? AND revisao = ? AND versao = ? AND etapa <> 'concluida'
                    AND (? OR fase IS NOT 'salvar_final')''',
                    (pendencia.id, *chave, pendencia.revisao, pendencia.versao, somente_conferencia))
                if mudou.rowcount == 0:
                    return False
            self._posses[chave] = (pendencia.id, trava)
            return True
        finally:
            if chave not in self._posses:
                trava.close()

    def marcar_navegacao(self, chave: str) -> None:
        """Persiste a intenção antes de reconhecer o aviso de salvamento financeiro."""
        posse = self._posses.get((chave, 'cancelar'))
        if posse is None:
            raise ValueError('A navegação exige a posse do cancelamento.')
        with self._sessao(escrita=True) as db:
            mudou = db.execute('''UPDATE intencoes SET navegacoes=navegacoes+1, versao=versao+1
                WHERE id=? AND etapa <> 'concluida' AND fase IS NOT 'salvar_final' ''', (posse[0],))
            if mudou.rowcount != 1:
                raise ValueError('Navegação financeira fora da etapa autorizada.')

    def observar_cancelamento(self, chave: str, *, cliente=None, fornecedor=None, retorno=None) -> None:
        posse = self._posses.get((chave, 'cancelar'))
        permitidos = (None, 'vazio', 'bloqueado', 'inconclusivo')
        if posse is None or cliente not in permitidos or fornecedor not in permitidos or retorno not in (None, 'sucesso', 'incerto'):
            raise ValueError('Observação de cancelamento inválida ou sem posse.')
        with self._sessao(escrita=True) as db:
            db.execute('''UPDATE intencoes SET financeiro_cliente=COALESCE(?,financeiro_cliente),
                          financeiro_fornecedor=COALESCE(?,financeiro_fornecedor),
                          retorno_final=COALESCE(?,retorno_final), versao=versao+1 WHERE id=?''',
                       (cliente, fornecedor, retorno, posse[0]))

    def marcar_fase(self, chave: str, fase: str) -> None:
        """Persiste a próxima ação de cancelamento antes de executá-la e mantém a posse."""
        if fase not in _FASES_CANCELAMENTO:
            raise ValueError('Fase de cancelamento inválida.')
        posse = self._posses.get((chave, 'cancelar'))
        if posse is None:
            raise ValueError('A fase exige uma reivindicação local do cancelamento.')
        identificador, _ = posse
        with self._sessao(escrita=True) as db:
            anterior = db.execute('''SELECT fase FROM intencoes
                                    WHERE id = ? AND etapa <> 'concluida' ''', (identificador,)).fetchone()
            permitidas = (None, *_FASES_CANCELAMENTO[:_FASES_CANCELAMENTO.index(fase) + 1])
            if anterior is None or anterior['fase'] == 'salvar_final' or anterior['fase'] not in permitidas:
                raise ValueError('A fase de cancelamento não pode retroceder nem repetir o salvamento final.')
            db.execute('''UPDATE intencoes SET fase = ?, etapa = 'iniciada', versao = versao + 1
                          WHERE id = ?''', (fase, identificador))

    def anotar(self, chave: str, etapa: str, numero: str | None, *, operacao: str | None = None,
               alvo_criacao: str | None = None) -> None:
        """Marca uma gravação como incerta ou conferida e libera sua trava."""
        if etapa not in ('incerta', 'concluida') or (numero is not None and not re.fullmatch(r'[0-9]+', numero)):
            raise ValueError('Etapa ou número de venda inválido.')
        posses = [par for par in self._posses if par[0] == chave and (operacao is None or par[1] == operacao)]
        if len(posses) != 1:
            raise ValueError('A atualização exige uma reivindicação local inequívoca.')
        [par] = posses
        if alvo_criacao is not None and (par[1] != 'criar' or etapa != 'concluida'
                                         or not re.fullmatch(r'[0-9a-f]{64}', alvo_criacao)):
            raise ValueError('A identidade original só pode ser registrada ao concluir a criação.')
        identificador, trava = self._posses[par]
        with self._sessao(escrita=True) as db:
            mudou = db.execute('''UPDATE intencoes SET etapa = ?, numero = COALESCE(?, numero),
                    alvo_hash = COALESCE(?, alvo_hash), versao = versao + 1
                WHERE id = ? AND etapa <> 'concluida'
                AND (numero IS NULL OR ? IS NULL OR numero = ?)
                AND (? <> 'concluida' OR COALESCE(?, numero) IS NOT NULL)''',
                (etapa, numero, alvo_criacao, identificador, numero, numero, etapa, numero))
            if mudou.rowcount == 0:
                raise ValueError('A atualização exige um número confirmado e coerente com a intenção.')
        del self._posses[par]
        trava.close()

    def reconciliar(self, pendencia: Pendencia, numero: str, *, alvo_criacao: str | None = None) -> bool:
        """Finaliza uma pendência após verificar a ficha sem reenviar a operação."""
        if not self._reivindicar(pendencia, somente_conferencia=True):
            return False
        par = pendencia.chave, pendencia.operacao
        try:
            self.anotar(pendencia.chave, 'concluida', numero, operacao=pendencia.operacao, alvo_criacao=alvo_criacao)
        except Exception:
            _, trava = self._posses.pop(par)
            trava.close()
            raise
        return True

    def fechar(self) -> None:
        """Libera as travas locais, preservando intenções ainda pendentes."""
        for _, trava in self._posses.values():
            trava.close()
        self._posses.clear()
