from dataclasses import dataclass
import csv
from pathlib import Path


@dataclass
class Imovel:
    tipo: str
    quartos: int = 1
    vagas: int = 0
    possui_criancas: bool = True


@dataclass
class Orcamento:
    imovel: Imovel
    aluguel_mensal: float
    contrato_total: float = 2000.00
    parcelas_contrato: int = 5

    @property
    def valor_parcela_contrato(self) -> float:
        return self.contrato_total / self.parcelas_contrato

    @property
    def total_primeiro_mes(self) -> float:
        return self.aluguel_mensal + self.valor_parcela_contrato


class CalculadoraAluguel:
    VALOR_APARTAMENTO = 700.00
    VALOR_CASA = 900.00
    VALOR_ESTUDIO = 1200.00
    CONTRATO = 2000.00

    def calcular(self, imovel: Imovel, parcelas_contrato: int = 5) -> Orcamento:
        tipo = imovel.tipo.lower().strip()

        if parcelas_contrato < 1 or parcelas_contrato > 5:
            raise ValueError("O contrato pode ser parcelado de 1 ate 5 vezes.")

        if tipo == "apartamento":
            aluguel = self.VALOR_APARTAMENTO
            if imovel.quartos == 2:
                aluguel += 200.00
            if imovel.vagas > 0:
                aluguel += 300.00
            if not imovel.possui_criancas:
                aluguel *= 0.95

        elif tipo == "casa":
            aluguel = self.VALOR_CASA
            if imovel.quartos == 2:
                aluguel += 250.00
            if imovel.vagas > 0:
                aluguel += 300.00

        elif tipo == "estudio":
            aluguel = self.VALOR_ESTUDIO
            if imovel.vagas == 2:
                aluguel += 250.00
            elif imovel.vagas > 2:
                aluguel += 250.00 + ((imovel.vagas - 2) * 60.00)

        else:
            raise ValueError("Tipo invalido. Use: apartamento, casa ou estudio.")

        return Orcamento(
            imovel=imovel,
            aluguel_mensal=round(aluguel, 2),
            contrato_total=self.CONTRATO,
            parcelas_contrato=parcelas_contrato,
        )


class ExportadorCSV:
    def exportar_12_parcelas(self, orcamento: Orcamento, caminho: str = "output/orcamento_12_parcelas.csv") -> Path:
        caminho_csv = Path(caminho)
        caminho_csv.parent.mkdir(parents=True, exist_ok=True)

        with caminho_csv.open("w", newline="", encoding="utf-8") as arquivo:
            escritor = csv.writer(arquivo, delimiter=";")
            escritor.writerow(["Mes", "Aluguel", "Parcela Contrato", "Total do Mes"])

            for mes in range(1, 13):
                parcela_contrato = orcamento.valor_parcela_contrato if mes <= orcamento.parcelas_contrato else 0.00
                total_mes = orcamento.aluguel_mensal + parcela_contrato
                escritor.writerow([
                    mes,
                    f"R$ {orcamento.aluguel_mensal:.2f}".replace(".", ","),
                    f"R$ {parcela_contrato:.2f}".replace(".", ","),
                    f"R$ {total_mes:.2f}".replace(".", ","),
                ])

        return caminho_csv


def perguntar_sim_nao(mensagem: str) -> bool:
    resposta = input(mensagem + " (s/n): ").lower().strip()
    return resposta == "s"


def main():
    print("=== Sistema de Orcamento de Aluguel - Imobiliaria R.M ===")
    print("Tipos disponiveis: apartamento, casa, estudio")

    tipo = input("Informe o tipo de imovel: ").lower().strip()

    if tipo in ["apartamento", "casa"]:
        quartos = int(input("Quantidade de quartos (1 ou 2): "))
        vagas = int(input("Deseja quantas vagas de garagem? Digite 0 ou 1: "))
        possui_criancas = perguntar_sim_nao("O cliente possui criancas?")
    elif tipo == "estudio":
        quartos = 1
        vagas = int(input("Quantidade de vagas de estacionamento: "))
        possui_criancas = True
    else:
        print("Tipo de imovel invalido.")
        return

    parcelas_contrato = int(input("Parcelar contrato em quantas vezes? Maximo 5: "))

    imovel = Imovel(tipo=tipo, quartos=quartos, vagas=vagas, possui_criancas=possui_criancas)
    calculadora = CalculadoraAluguel()
    orcamento = calculadora.calcular(imovel, parcelas_contrato)

    print("\n=== Resultado do Orcamento ===")
    print(f"Tipo de imovel: {orcamento.imovel.tipo.title()}")
    print(f"Aluguel mensal: R$ {orcamento.aluguel_mensal:.2f}")
    print(f"Contrato imobiliario: R$ {orcamento.contrato_total:.2f}")
    print(f"Parcelas do contrato: {orcamento.parcelas_contrato}x de R$ {orcamento.valor_parcela_contrato:.2f}")
    print(f"Total nos primeiros {orcamento.parcelas_contrato} meses: R$ {orcamento.total_primeiro_mes:.2f}")

    gerar_csv = perguntar_sim_nao("Deseja gerar o arquivo CSV com 12 parcelas?")
    if gerar_csv:
        caminho = ExportadorCSV().exportar_12_parcelas(orcamento)
        print(f"Arquivo CSV gerado em: {caminho}")


if __name__ == "__main__":
    main()
