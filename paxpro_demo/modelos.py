from datetime import date
from hashlib import sha256
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator


CampoTexto = Literal[
    "fornecedor", "hotel", "localizador", "acomodacao", "categoria", "regime",
]
CampoData = Literal["emissao", "entrada", "saida"]
Campo = CampoTexto | CampoData | Literal["tarifa_centavos", "viajantes", "comprador"]
TipoResposta = Literal["aprovacao", "correcao", "recusa", "candidata", "adiamento", "duvida"]
Centavos = Annotated[int, Field(strict=True, ge=0)]


class Pessoa(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nome: str
    sobrenome: str | None = None
    fontes: dict[str, str] = Field(default_factory=dict, exclude=True)


class Hospedagem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    fornecedor: str | None = None
    hotel: str | None = None
    emissao: date | None = None
    localizador: str | None = None
    entrada: date | None = None
    saida: date | None = None
    acomodacao: str | None = None
    categoria: str | None = None
    regime: str | None = None
    viajantes: list[Pessoa] = Field(default_factory=list)
    tarifa_centavos: Centavos | None = None
    fontes: dict[str, str] = Field(default_factory=dict, exclude=True)

    @model_validator(mode="after")
    def validar_periodo(self) -> Self:
        if self.entrada is not None and self.saida is not None and self.saida <= self.entrada:
            raise ValueError("A saída deve ocorrer depois da entrada.")
        return self


class Confirmacao(BaseModel):
    model_config = ConfigDict(extra="forbid")

    itens: list[Hospedagem] = Field(default_factory=list)
    outros_produtos: list[str] = Field(default_factory=list)
    comprador: Pessoa | None = None
    fontes: dict[str, str] = Field(default_factory=dict, exclude=True)


class Alteracao(BaseModel):
    model_config = ConfigDict(extra="forbid")

    campo: Campo
    valor: str | date | int | Pessoa | list[Pessoa] | None
    fonte: str


class Resposta(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tipo: TipoResposta
    alteracoes: list[Alteracao] = Field(default_factory=list)
    candidata: str | None = None

    @model_validator(mode="after")
    def validar_conteudo(self) -> Self:
        if (self.tipo == "correcao") != bool(self.alteracoes):
            raise ValueError("Uma correção precisa indicar quais campos mudam.")
        if len({alteracao.campo for alteracao in self.alteracoes}) != len(self.alteracoes):
            raise ValueError("A correção contém mais de um valor para o mesmo campo.")
        if (self.tipo == "candidata") != bool(self.candidata and self.candidata.strip()):
            raise ValueError("A seleção precisa indicar qual é a candidata.")
        return self


class Recibo(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    conta: str
    numero: str
    titulo: str
    localizador: str
    hospede: str
    hotel: str
    entrada: date
    saida: date
    posicao_item: str
    id_viajante: str | None
    id_contato: str | None
    digest: str

    def hash_alvo(self) -> str:
        """Identifica a venda, o item e o contato mesmo quando o PaxPro recalcula a tarifa."""
        dados = self.model_dump_json(exclude={"digest"})
        return sha256(dados.encode("utf-8")).hexdigest()


class Turno(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    mensagem: str
    pergunta: str = ""
    revisao: str
    recibo: Recibo | None = None
