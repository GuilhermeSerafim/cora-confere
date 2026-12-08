from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import date
from threading import Barrier

import pytest

from paxpro_demo.modelos import Confirmacao, Hospedagem, Pessoa
from paxpro_demo.paxpro import Revisao
from paxpro_demo.registro import Registro, chave_operacao, digest_revisao


DIGEST = '1' * 64


def _revisao():
    return Revisao(
        titulo='TESTE AZUL',
        dados=Confirmacao(
            comprador=None,
            itens=[Hospedagem(
                fornecedor='Fornecedor', hotel='Hotel', localizador='AZUL-12',
                emissao=date(2026, 12, 8), entrada=date(2027, 2, 15), saida=date(2027, 2, 17),
                acomodacao='Duplo', categoria='Standard', regime='Café', tarifa_centavos=0,
                viajantes=[Pessoa(nome='Viajante Fictícia', sobrenome='Azul')],
            )],
        ),
        comprador_exibido='', diarias=2, bruto_centavos=0, liquido_centavos=0,
        taxas_centavos=0, desconto_centavos=0, adicional_centavos=0, tarifa_total_centavos=0,
        moeda='Real', pendencias=[], ambiguidades={}, data_venda='08/12/2026', consultor='Cons.',
        comprador_apos_gravar=Pessoa(nome='Comprador Fictício', sobrenome='Dourado'),
    )


def test_dois_escritores_e_reinicio(tmp_path):
    caminho = tmp_path / 'journal.sqlite3'
    primeiro, segundo = Registro(caminho), Registro(caminho)
    chave = chave_operacao('Agência de Teste', 'AZUL-12')
    assert primeiro.iniciar(chave, 'criar', 'rev-1', referencia='AZUL-12', digest=DIGEST)
    assert not segundo.iniciar(chave, 'criar', 'rev-2', referencia='AZUL-12', digest=DIGEST)
    with pytest.raises(ValueError):
        segundo.anotar(chave, 'concluida', '127')
    primeiro.fechar()

    reiniciado = Registro(caminho)
    [pendencia] = reiniciado.pendentes()
    assert (pendencia.chave, pendencia.operacao, pendencia.etapa) == (chave, 'criar', 'iniciada')
    assert (pendencia.referencia, pendencia.revisao, pendencia.digest, pendencia.numero) == (
        'AZUL-12', 'rev-1', DIGEST, None,
    )
    assert not reiniciado.iniciar(chave, 'criar', 'rev-2', referencia='AZUL-12', digest=DIGEST)
    assert reiniciado.reconciliar(pendencia, '127')
    assert reiniciado.pendentes() == []
    assert reiniciado.ultima_concluida(chave, 'criar').numero == '127'


def test_conclusao_grava_hash_original_e_numero_atomicamente(tmp_path):
    import sqlite3
    from contextlib import closing
    caminho = tmp_path / "registro.db"
    chave = chave_operacao("Demo", "A")
    reg = Registro(caminho)
    assert reg.iniciar(chave, "criar", "r1", referencia="A", digest=DIGEST)
    reg.anotar(chave, "incerta", "321")
    with closing(sqlite3.connect(caminho)) as db, db:
        db.execute("""CREATE TRIGGER exigir_identidade_original BEFORE UPDATE ON intencoes
            WHEN (NEW.etapa = 'concluida') != (NEW.alvo_hash IS NOT NULL)
            BEGIN SELECT RAISE(ABORT, 'identidade fora da conclusão'); END""")
    alvo = "a" * 64
    [pendencia] = reg.pendentes()
    with pytest.raises(ValueError):
        reg.reconciliar(pendencia, "322", alvo_criacao=alvo)
    [pendencia] = reg.pendentes()
    assert pendencia.etapa == "incerta" and pendencia.alvo_hash is None
    assert reg.reconciliar(pendencia, "321", alvo_criacao=alvo)
    reg.fechar()
    concluida = Registro(caminho).ultima_concluida(chave, "criar")
    assert (concluida.numero, concluida.alvo_hash, concluida.etapa) == ("321", alvo, "concluida")


def test_reivindicacoes_atomicas_por_conta_referencia_e_operacao(tmp_path):
    caminho = tmp_path / 'journal.sqlite3'
    Registro(caminho)
    barreira = Barrier(2)
    chave = chave_operacao('Agência  De Teste', '123')
    assert chave == chave_operacao(' agência de teste ', '123')

    def disputar(revisao):
        registro = Registro(caminho)
        barreira.wait(timeout=10)
        try:
            return registro.iniciar(chave, 'criar', revisao, referencia='123', digest=DIGEST)
        finally:
            registro.fechar()

    with ThreadPoolExecutor(max_workers=2) as executor:
        assert sorted(executor.map(disputar, ['rev-1', 'rev-2'])) == [False, True]

    registro = Registro(caminho)
    assert registro.iniciar(chave, 'cancelar', 'rev-3', referencia='123', digest=DIGEST)
    assert registro.iniciar(chave_operacao('Outra agência', '123'), 'criar', 'rev-4', referencia='123', digest=DIGEST)
    assert registro.iniciar(chave_operacao('Agência de Teste', '999'), 'criar', 'rev-5', referencia='999', digest=DIGEST)
    registro.fechar()


def test_revisao_concluida_e_estadia_distinta_sob_o_mesmo_localizador(tmp_path):
    registro = Registro(tmp_path / 'journal.sqlite3')
    chave = chave_operacao('Agência', 'AZUL-12')
    referencia = {'referencia': 'AZUL-12'}
    assert registro.iniciar(chave, 'criar', 'rev-1', digest=DIGEST, **referencia)
    registro.anotar(chave, 'concluida', '127')
    anterior = registro.ultima_concluida(chave, 'criar')
    assert not registro.iniciar(chave, 'criar', 'rev-2', digest='2' * 64, **referencia)
    assert not registro.iniciar(chave, 'criar', 'rev-1', digest=DIGEST, apos=anterior.id, **referencia)
    assert not registro.iniciar(chave, 'criar', 'rev-2', digest=DIGEST, apos=anterior.id, **referencia)
    assert registro.iniciar(chave, 'criar', 'rev-2', digest='2' * 64, apos=anterior.id, **referencia)
    assert registro.ultima_concluida(chave, 'criar') == anterior
    registro.anotar(chave, 'concluida', '128')
    assert not registro.iniciar(chave, 'criar', 'rev-3', digest='3' * 64, apos=anterior.id, **referencia)
    assert not registro.iniciar(chave, 'criar', 'rev-3', digest=DIGEST, apos=registro.ultima_concluida(chave, 'criar').id, **referencia)


def test_cancelamento_interrompido_e_retomada_exclusiva(tmp_path):
    caminho = tmp_path / 'journal.sqlite3'
    primeiro, segundo = Registro(caminho), Registro(caminho)
    conta, numero = 'Agência Fictícia', '127'
    chave = chave_operacao(conta, numero)
    revisao = _revisao()
    digest = digest_revisao(revisao, antes_de_gravar=True)
    assert primeiro.iniciar(chave, 'cancelar', 'rev-1', referencia=numero, digest=digest)
    [pendencia] = segundo.pendentes()
    assert not segundo.reivindicar(pendencia)
    assert not segundo.reconciliar(pendencia, numero)
    primeiro.fechar()

    recuperado = Registro(caminho)
    [pendencia] = recuperado.pendentes()
    assert pendencia.chave == chave_operacao(conta, pendencia.referencia)
    assert (pendencia.numero, pendencia.referencia, pendencia.digest) == (numero, numero, digest)
    assert recuperado.reivindicar(pendencia)
    assert not segundo.reivindicar(pendencia)
    with pytest.raises(ValueError):
        recuperado.anotar(chave, 'concluida', '128')
    recuperado.anotar(chave, 'incerta', None)
    assert not segundo.reivindicar(pendencia)
    [atual] = segundo.pendentes()
    assert (atual.etapa, atual.numero) == ('incerta', numero)
    assert segundo.reconciliar(atual, numero)
    assert not segundo.reconciliar(atual, numero)
    assert caminho.read_bytes().find('Viajante Fictícia'.encode()) == -1
    assert caminho.read_bytes().find('Comprador Fictício'.encode()) == -1


def test_digest_canonico_compara_comprador_datas_tarifa_e_dados_reabertos():
    aprovada = _revisao()
    digest = digest_revisao(aprovada, antes_de_gravar=True)
    ficha = replace(
        aprovada, data_venda='2026-12-08', comprador_apos_gravar=None,
        comprador_exibido=' COMPRADOR  FICTÍCIO DOURADO ',
        dados=aprovada.dados.model_copy(update={'comprador': Pessoa(nome='Comprador', sobrenome='Fictício Dourado')}),
    )
    assert len(digest) == 64
    assert digest_revisao(ficha) == digest
    assert digest_revisao(replace(ficha, comprador_exibido='Outra Pessoa')) != digest
    assert digest_revisao(replace(ficha, bruto_centavos=1)) != digest
    ficha.dados.itens[0].saida = date(2027, 2, 18)
    assert digest_revisao(ficha) != digest


def test_queda_do_processo_preserva_intencao_e_libera_retomada(tmp_path):
    import subprocess
    import sys

    caminho = tmp_path / 'journal.sqlite3'
    filho = subprocess.run([sys.executable, '-c', '''
import os
import sys
from paxpro_demo.registro import Registro, chave_operacao
registro = Registro(sys.argv[1])
chave = chave_operacao('Agência', 'AZUL-12')
assert registro.iniciar(chave, 'criar', 'rev-1', referencia='AZUL-12', digest='1' * 64)
os._exit(23)
''', str(caminho)], timeout=15)
    assert filho.returncode == 23
    reiniciado = Registro(caminho)
    [pendencia] = reiniciado.pendentes()
    assert pendencia.etapa == 'iniciada'
    assert reiniciado.reconciliar(pendencia, '127')
    assert reiniciado.pendentes() == []


@pytest.mark.parametrize('fase', ['remover_viajante', 'cancelar_item', 'salvar_final'])
def test_cancelamento_recupera_fase_apos_queda(tmp_path, fase):
    import subprocess
    import sys

    caminho = tmp_path / 'journal.sqlite3'
    filho = subprocess.run([sys.executable, '-c', '''
import os
import sys
from paxpro_demo.registro import Registro, chave_operacao
registro = Registro(sys.argv[1])
chave = chave_operacao('Agência', '127')
assert registro.iniciar(chave, 'cancelar', 'rev-1', referencia='127', digest='1' * 64)
registro.marcar_fase(chave, sys.argv[2])
os._exit(23)
''', str(caminho), fase], timeout=15)
    assert filho.returncode == 23
    reiniciado = Registro(caminho)
    [pendencia] = reiniciado.pendentes()
    assert (pendencia.etapa, pendencia.fase, pendencia.numero) == ('iniciada', fase, '127')
    if fase == 'salvar_final':
        assert not reiniciado.reivindicar(pendencia)
        assert not reiniciado.reivindicar(replace(pendencia, fase=None))
        assert reiniciado.reconciliar(pendencia, '127')
        assert reiniciado.ultima_concluida(pendencia.chave, 'cancelar').fase == 'salvar_final'
    else:
        assert reiniciado.reivindicar(pendencia)
        reiniciado.anotar(pendencia.chave, 'incerta', None)
        [incerta] = reiniciado.pendentes()
        assert (incerta.etapa, incerta.fase, incerta.numero) == ('incerta', fase, '127')


def test_fase_so_avanca_com_posse_atual_e_salvar_final_fica_persistido(tmp_path):
    caminho = tmp_path / 'journal.sqlite3'
    primeiro, segundo = Registro(caminho), Registro(caminho)
    chave = chave_operacao('Agência', '127')
    assert primeiro.iniciar(chave, 'cancelar', 'rev-1', referencia='127', digest=DIGEST)
    [inicio] = segundo.pendentes()
    assert inicio.fase is None
    primeiro.marcar_fase(chave, 'remover_viajante')
    [remocao] = segundo.pendentes()
    assert remocao.fase == 'remover_viajante'
    assert not segundo.reivindicar(remocao)
    with pytest.raises(ValueError):
        segundo.marcar_fase(chave, 'cancelar_item')

    primeiro.anotar(chave, 'incerta', None)
    assert not segundo.reivindicar(remocao)
    [incerta] = segundo.pendentes()
    assert segundo.reivindicar(incerta)
    segundo.marcar_fase(chave, 'cancelar_item')
    with pytest.raises(ValueError):
        primeiro.marcar_fase(chave, 'salvar_final')
    with pytest.raises(ValueError):
        segundo.marcar_fase(chave, 'remover_viajante')
    segundo.marcar_fase(chave, 'salvar_final')
    with pytest.raises(ValueError):
        segundo.marcar_fase(chave, 'salvar_final')
    segundo.anotar(chave, 'incerta', None)
    [salvamento] = primeiro.pendentes()
    assert (salvamento.fase, salvamento.etapa) == ('salvar_final', 'incerta')
    assert not primeiro.reivindicar(salvamento)
    assert primeiro.reconciliar(salvamento, '127')


def test_migracao_de_pendencia_antiga_de_cancelamento_e_somente_leitura(tmp_path):
    import sqlite3
    from contextlib import closing

    caminho = tmp_path / 'journal.sqlite3'
    with closing(sqlite3.connect(caminho)) as db, db:
        db.execute('''CREATE TABLE intencoes (
            id INTEGER PRIMARY KEY, chave TEXT NOT NULL, operacao TEXT NOT NULL, revisao TEXT NOT NULL,
            referencia TEXT NOT NULL, digest TEXT NOT NULL, etapa TEXT NOT NULL, numero TEXT,
            versao INTEGER NOT NULL DEFAULT 0, UNIQUE (chave, operacao, revisao))''')
        db.executemany('''INSERT INTO intencoes (chave, operacao, revisao, referencia, digest, etapa, numero)
                          VALUES (?, ?, ?, ?, ?, ?, ?)''', [
            (chave_operacao('Agência', '127'), 'cancelar', 'rev-1', '127', DIGEST, 'incerta', '127'),
            (chave_operacao('Agência', 'AZUL-12'), 'criar', 'rev-2', 'AZUL-12', DIGEST, 'iniciada', None),
        ])

    registro = Registro(caminho)
    cancelamento, criacao = registro.pendentes()
    assert (cancelamento.fase, criacao.fase) == ('salvar_final', None)
    assert not registro.reivindicar(cancelamento)
    assert registro.reconciliar(cancelamento, '127')
    assert registro.reconciliar(criacao, '128')


def test_retirada_pre_clique_exige_primeira_posse_e_invalida_a_revisao(tmp_path):
    caminho = tmp_path / "registro.db"
    titular, outra = Registro(caminho), Registro(caminho)
    ref = "A-32"
    chave = chave_operacao("Demo", ref)
    def iniciar(registro, revisao):
        return registro.iniciar(chave, "criar", revisao, referencia=ref, digest=DIGEST)
    try:
        assert iniciar(titular, "r1")
        with pytest.raises(ValueError):
            outra.retirar_criacao_nao_enviada(chave, "r1")
        with pytest.raises(ValueError):
            titular.retirar_criacao_nao_enviada(chave, "obsoleta")
        assert len(outra.pendentes()) == 1
        titular.retirar_criacao_nao_enviada(chave, "r1")
        assert not outra.pendentes() and not iniciar(outra, "r1")
        assert iniciar(outra, "r2")
        outra.anotar(chave, "incerta", None)
        [p] = titular.pendentes()
        assert titular.reivindicar(p)
        with pytest.raises(ValueError):
            titular.retirar_criacao_nao_enviada(chave, "r2")
        assert titular.pendentes()[0].etapa == "incerta"
    finally:
        titular.fechar()
        outra.fechar()



def test_pendencia_obsoleta_nao_reivindica_a_nova_criacao_apos_retirada(tmp_path):
    caminho = tmp_path / "registro.db"
    primeiro = Registro(caminho)
    ref = "A-20"
    chave = chave_operacao("Demo", ref)
    assert primeiro.iniciar(chave, "criar", "r1", referencia=ref, digest=DIGEST)
    [antiga] = primeiro.pendentes()
    primeiro.retirar_criacao_nao_enviada(chave, "r1")
    assert primeiro.iniciar(chave, "criar", "r2", referencia=ref, digest=DIGEST)
    primeiro.fechar()
    novo = Registro(caminho)
    try:
        assert not novo.reconciliar(antiga, "42")
        [atual] = novo.pendentes()
        assert atual.revisao == "r2" and novo.reconciliar(atual, "77")
    finally:
        novo.fechar()
