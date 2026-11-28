# Sistema especialista didático que simula a análise antifraude no varejo.
# Avalia vendas fictícias e recomenda ações como verificar uma compra ou
# bloquear um cartão. As conclusões são exibidas no terminal e salvas em CSV.
import csv
from pathlib import Path

# Convenção do cenário didático: compras de R$ 1.000,00 ou mais são de alto valor.
LIMIAR_VALOR_ALTO = 1000.0


class Regra:
    def __init__(self, condicoes, conclusao):
        self.condicoes = set(condicoes)
        self.conclusao = conclusao

    def atende(self, fatos):
        return self.condicoes.issubset(fatos)


class Motor:
    def __init__(self):
        self.regras = []

    def add_regra(self, regra):
        self.regras.append(regra)

    def verificar(self, fatos):
        fatos = set(fatos)
        novas_conclusoes = True

        # No encadeamento para frente, cada conclusão vira um fato que pode
        # ativar outras regras. O processo termina quando não há novos fatos.
        while novas_conclusoes:
            novas_conclusoes = False

            for regra in self.regras:
                if regra.atende(fatos):
                    if regra.conclusao not in fatos:

                        fatos.add(regra.conclusao)
                        novas_conclusoes = True

                        print(f"[Nova Conclusão] {regra.conclusao}")

        return fatos



if __name__ == "__main__":
    motor = Motor()

    # Recusas repetidas levantam suspeita de fraude, que pode levar a
    # bloqueio ou verificação conforme o valor e o horário da compra.
    motor.add_regra(
        Regra(
            ["cartao_recusado_varias_vezes"],
            "suspeita_de_fraude"
        )
    )

    
    motor.add_regra(
        Regra(
            ["suspeita_de_fraude", "valor_alto"],
            "bloquear_compra"
        )
    )

    
    motor.add_regra(
        Regra(
            ["suspeita_de_fraude", "compra_madrugada"],
            "solicitar_verificacao"
        )
    )

    
    motor.add_regra(
        Regra(
            ["endereco_entrega_diferente", "eletronico_alto_valor"],
            "risco_de_roubo_de_conta"
        )
    )

    
    motor.add_regra(
        Regra(
            ["cartao_vencido"],
            "recusar_pagamento"
        )
    )

   
    motor.add_regra(
        Regra(
            ["senha_incorreta"],
            "solicitar_nova_senha"
        )
    )

    
    motor.add_regra(
        Regra(
            ["senha_incorreta_varias_vezes"],
            "bloquear_cartao"
        )
    )

    
    motor.add_regra(
        Regra(
            ["saldo_insuficiente"],
            "recusar_pagamento"
        )
    )

    
    motor.add_regra(
        Regra(
            ["compra_internacional", "valor_alto"],
            "verificar_compra"
        )
    )

    
    motor.add_regra(
        Regra(
            ["muitas_compras_seguidas"],
            "atividade_suspeita"
        )
    )

    
    motor.add_regra(
        Regra(
            ["atividade_suspeita", "valor_alto"],
            "solicitar_verificacao"
        )
    )

    
    motor.add_regra(
        Regra(
            ["cartao_roubado"],
            "bloquear_cartao"
        )
    )

    
    motor.add_regra(
        Regra(
            ["cartao_clonado"],
            "suspeita_de_fraude"
        )
    )

    
    motor.add_regra(
        Regra(
            ["cliente_novo", "valor_alto"],
            "analisar_compra"
        )
    )

    
    motor.add_regra(
        Regra(
            ["dispositivo_desconhecido"],
            "verificar_identidade"
        )
    )

    
    motor.add_regra(
        Regra(
            ["endereco_entrega_diferente", "valor_alto"],
            "solicitar_verificacao"
        )
    )

    # A simulação também acompanha o fluxo de uma venda aprovada, da
    # confirmação do pagamento à liberação da entrega.
    motor.add_regra(
        Regra(
            ["pagamento_aprovado"],
            "confirmar_pagamento"
        )
    )

    
    motor.add_regra(
        Regra(
            ["confirmar_pagamento", "produto_disponivel"],
            "preparar_pedido"
        )
    )

    
    motor.add_regra(
        Regra(
            ["preparar_pedido", "endereco_confirmado"],
            "liberar_entrega"
        )
    )

    
    motor.add_regra(
        Regra(
            ["bloquear_compra"],
            "avisar_cliente"
        )
    )

    
    arquivo_csv = (
        Path(__file__).parent
        / "base_dados"
        / "vendas_ficticias_50.csv"
    )

    print("=== Sistema Especialista Antifraude para Varejo ===")
    print("Simulação acadêmica de um serviço de análise de risco em vendas.")
    print("O sistema lê vendas fictícias e aplica regras a sinais como recusas")
    print("repetidas no cartão, compras de alto valor e endereço de entrega diferente.")
    print("As conclusões indicam ações simuladas, como solicitar uma verificação")
    print("ou bloquear uma compra. O relatório em CSV reúne os resultados por venda.")

    relatorio = []

    with arquivo_csv.open(encoding="utf-8-sig", newline="") as arquivo:
        vendas = csv.DictReader(arquivo)

        for venda in vendas:
            # Cada indicador marcado com 1 vira um fato inicial sobre a venda.
            fatos = {
                coluna
                for coluna, valor in venda.items()
                if valor == "1"
            }
            # valor_alto é derivado do valor numérico para evitar divergência
            # entre um indicador duplicado no CSV e o valor real da venda.
            if float(venda["valor"]) >= LIMIAR_VALOR_ALTO:
                fatos.add("valor_alto")

            print(f"\nVenda {venda['venda_id']} (cliente {venda['cliente_id']}):")
            resultado = motor.verificar(fatos)
            # O relatório registra as conclusões inferidas a partir dos fatos iniciais.
            conclusoes = resultado - fatos

            if conclusoes:
                print("Conclusões:", ", ".join(sorted(conclusoes)))
            else:
                print("Conclusões: nenhuma")

            relatorio.append({
                "venda_id": venda["venda_id"],
                "cliente_id": venda["cliente_id"],
                "valor": venda["valor"],
                "status_pagamento": venda["status_pagamento"],
                "conclusoes": ", ".join(sorted(conclusoes)) or "nenhuma"
            })

    arquivo_relatorio = Path(__file__).parent / "relatorio_antifraude.csv"

    with arquivo_relatorio.open("w", encoding="utf-8-sig", newline="") as arquivo:
        campos = ["venda_id", "cliente_id", "valor", "status_pagamento", "conclusoes"]
        escritor = csv.DictWriter(arquivo, fieldnames=campos, delimiter=";")
        escritor.writeheader()
        escritor.writerows(relatorio)

    print(f"\nTotal de vendas analisadas: {len(relatorio)}")
    print(f"Relatório gerado: {arquivo_relatorio.name}")
