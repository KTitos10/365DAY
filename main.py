
import flet as ft
from datetime import date, timedelta
from pathlib import Path
import calendar
import json


def main(page: ft.Page):
    # CONFIGURAÇÃO
    page.title = "365DAY"
    page.bgcolor = "#F6F6F8"
    page.padding = 0
    page.theme_mode = ft.ThemeMode.LIGHT

    VERMELHO = "#D92332"
    FUNDO = "#F6F6F8"
    BRANCO = "#FFFFFF"
    CINZENTO = "#777777"
    TEXTO = "#242424"

    ficheiro_dados = Path(__file__).with_name("dados_365day.json")

    tenis = []
    utilizacao = {}
    habitos = []

    data_selecionada = date.today()
    mes_visivel = date.today().replace(day=1)
    pagina_atual = "Início"

    # CARREGAR DADOS
    if ficheiro_dados.exists():
        try:
            dados = json.loads(
                ficheiro_dados.read_text(encoding="utf-8")
            )
            tenis = dados.get("tenis", [])
            utilizacao = dados.get("utilizacao", {})
            habitos = dados.get("habitos", [])

        except (json.JSONDecodeError, OSError):
            pass

    def guardar_dados():
        dados = {
            "tenis": tenis,
            "utilizacao": utilizacao,
            "habitos": habitos
        }

        ficheiro_dados.write_text(
            json.dumps(dados, ensure_ascii=False, indent=4),
            encoding="utf-8"
        )

    # ELEMENTOS PRINCIPAIS
    conteudo = ft.Column(
        spacing=18,
        scroll=ft.ScrollMode.AUTO,
        expand=True
    )

    campo_nome = ft.TextField(
        label="Nome dos ténis",
        hint_text="Ex.: Nike Air Force 1",
        border_color=VERMELHO,
        focused_border_color=VERMELHO,
        bgcolor=BRANCO,
        expand=True
    )

    campo_habito = ft.TextField(
        label="Nome do hábito",
        hint_text="Ex.: Ler 10 páginas",
        border_color=VERMELHO,
        focused_border_color=VERMELHO,
        bgcolor=BRANCO,
        expand=True
    )

    # FUNÇÕES GERAIS

    def criar_cartao(controls):
        return ft.Container(
            content=ft.Column(controls, spacing=10),
            bgcolor=BRANCO,
            padding=18,
            border_radius=16,
        )

    def obter_tenis_de_hoje():
        hoje = date.today().isoformat()
        return utilizacao.get(
            hoje,
            "Ainda não escolheste um par."
        )

    def habitos_concluidos_hoje():
        hoje = date.today().isoformat()

        return sum(
            hoje in h["concluidos"]
            for h in habitos
        )

    def calcular_sequencia(habito):
        dias = set(habito["concluidos"])
        hoje = date.today()

        inicio = (
            hoje if hoje.isoformat() in dias
            else hoje - timedelta(days=1)
        )

        sequencia = 0
        dia = inicio

        while dia.isoformat() in dias:
            sequencia += 1
            dia -= timedelta(days=1)

        return sequencia

    def mudar_pagina(nome):
        nonlocal pagina_atual
        pagina_atual = nome

        atualizar_navegacao()

        if nome == "Início":
            mostrar_inicio()
        elif nome == "Hábitos":
            mostrar_habitos()
        elif nome == "Ténis":
            mostrar_tenis()
        elif nome == "Calendário":
            mostrar_calendario()

    # PÁGINA INICIAL

    def mostrar_inicio():
        concluidos = habitos_concluidos_hoje()
        total = len(habitos)

        percentagem = (
            round(concluidos / total * 100)
            if total > 0 else 0
        )

        sequencias = [
            calcular_sequencia(h)
            for h in habitos
        ]

        maior_sequencia = max(sequencias, default=0)

        conteudo.controls = [
            ft.Text(
                "Olá! 👋",
                size=30,
                weight=ft.FontWeight.BOLD,
                color=TEXTO
            ),

            ft.Text(
                "Pequenos passos. Grandes resultados.",
                size=14,
                color=CINZENTO
            ),

            # PROGRESSO DIÁRIO
            criar_cartao([
                ft.Text(
                    "PROGRESSO DE HOJE",
                    size=12,
                    weight=ft.FontWeight.BOLD,
                    color=CINZENTO
                ),

                ft.Row([
                    ft.Text(
                        f"{concluidos}/{total}",
                        size=34,
                        weight=ft.FontWeight.BOLD,
                        color=VERMELHO
                    ),
                    ft.Container(expand=True),
                    ft.Text(
                        f"{percentagem}%",
                        size=22,
                        weight=ft.FontWeight.BOLD,
                        color=VERMELHO
                    )
                ]),

                ft.Text(
                    "Hábitos concluídos hoje",
                    size=13,
                    color=CINZENTO
                ),

                ft.ProgressBar(
                    value=percentagem / 100,
                    color=VERMELHO,
                    bgcolor="#EEEEEE",
                    bar_height=8,
                ),
            ]),

            # ESTATÍSTICAS
            ft.Row([
                ft.Container(
                    content=ft.Column([
                        ft.Text("🔥", size=24),
                        ft.Text(
                            str(maior_sequencia),
                            size=27,
                            weight=ft.FontWeight.BOLD,
                            color=VERMELHO
                        ),
                        ft.Text(
                            "Maior sequência atual",
                            size=11,
                            color=CINZENTO
                        )
                    ], spacing=5),
                    bgcolor=BRANCO,
                    padding=15,
                    border_radius=16,
                    expand=True
                ),

                ft.Container(
                    content=ft.Column([
                        ft.Text("✓", size=24, color=VERMELHO),
                        ft.Text(
                            str(concluidos),
                            size=27,
                            weight=ft.FontWeight.BOLD,
                            color=VERMELHO
                        ),
                        ft.Text(
                            "Concluídos hoje",
                            size=11,
                            color=CINZENTO
                        )
                    ], spacing=5),
                    bgcolor=BRANCO,
                    padding=15,
                    border_radius=16,
                    expand=True
                )
            ], spacing=10),

            # TÉNIS DE HOJE
            criar_cartao([
                ft.Text(
                    "TÉNIS DE HOJE",
                    size=12,
                    weight=ft.FontWeight.BOLD,
                    color=CINZENTO
                ),

                ft.Row([
                    ft.Text("👟", size=28),
                    ft.Column([
                        ft.Text(
                            obter_tenis_de_hoje(),
                            weight=ft.FontWeight.BOLD,
                            color=TEXTO
                        ),
                        ft.Text(
                            "O par escolhido para hoje",
                            size=12,
                            color=CINZENTO
                        )
                    ], spacing=3, expand=True)
                ])
            ]),

            # ATALHO PARA HÁBITOS
            ft.Row([
                ft.Text(
                    "Os meus hábitos",
                    size=19,
                    weight=ft.FontWeight.BOLD,
                    color=TEXTO,
                    expand=True
                ),

                ft.TextButton(
                    "Ver todos →",
                    on_click=lambda e: mudar_pagina("Hábitos"),
                    style=ft.ButtonStyle(color=VERMELHO)
                )
            ]),

            *[
                ft.Container(
                    content=ft.Row([
                        ft.Text(
                            "✓" if date.today().isoformat()
                            in h["concluidos"] else "○",
                            color=VERMELHO,
                            size=19
                        ),
                        ft.Text(
                            h["nome"],
                            expand=True,
                            color=TEXTO
                        ),
                        ft.Text(
                            f"🔥 {calcular_sequencia(h)}",
                            color=VERMELHO,
                            size=13
                        )
                    ]),
                    bgcolor=BRANCO,
                    padding=12,
                    border_radius=12
                )
                for h in habitos
            ]
        ]

        page.update()

    # HÁBITOS

    def adicionar_habito(e):
        nome = campo_habito.value.strip()

        if not nome:
            campo_habito.error_text = "Escreve o nome do hábito."
            page.update()
            return

        if any(
            h["nome"].lower() == nome.lower()
            for h in habitos
        ):
            campo_habito.error_text = "Já adicionaste este hábito."
            page.update()
            return

        habitos.append({
            "nome": nome,
            "concluidos": []
        })

        campo_habito.value = ""
        campo_habito.error_text = None

        guardar_dados()
        mostrar_habitos()

    def alterar_habito(nome, concluido):
        hoje = date.today().isoformat()

        for habito in habitos:
            if habito["nome"] == nome:
                if concluido:
                    if hoje not in habito["concluidos"]:
                        habito["concluidos"].append(hoje)
                else:
                    if hoje in habito["concluidos"]:
                        habito["concluidos"].remove(hoje)
                break

        guardar_dados()
        mostrar_habitos()

    def apagar_habito(nome):
        habitos[:] = [
            h for h in habitos
            if h["nome"] != nome
        ]

        guardar_dados()
        mostrar_habitos()

    def mostrar_habitos():
        hoje = date.today().isoformat()
        lista = []

        for habito in habitos:
            nome = habito["nome"]
            concluido = hoje in habito["concluidos"]
            sequencia = calcular_sequencia(habito)

            lista.append(
                criar_cartao([
                    ft.Row([
                        ft.Checkbox(
                            label=nome,
                            value=concluido,
                            active_color=VERMELHO,
                            on_change=lambda e, n=nome:
                                alterar_habito(n, e.control.value),
                            expand=True
                        ),

                        ft.IconButton(
                            icon=ft.Icons.DELETE_OUTLINE,
                            icon_color="#AAAAAA",
                            tooltip="Apagar hábito",
                            on_click=lambda e, n=nome:
                                apagar_habito(n)
                        )
                    ]),

                    ft.Text(
                        f"🔥 {sequencia} dias seguidos",
                        color=VERMELHO if sequencia > 0 else CINZENTO,
                        size=13,
                        weight=ft.FontWeight.BOLD
                    )
                ])
            )

        if not habitos:
            lista.append(
                ft.Text(
                    "Ainda não adicionaste hábitos.",
                    color=CINZENTO
                )
            )

        conteudo.controls = [
            ft.Text(
                "Os meus hábitos",
                size=28,
                weight=ft.FontWeight.BOLD,
                color=TEXTO
            ),

            ft.Text(
                "Constrói bons hábitos todos os dias.",
                color=CINZENTO
            ),

            criar_cartao([
                ft.Text(
                    "NOVO HÁBITO",
                    size=12,
                    weight=ft.FontWeight.BOLD,
                    color=CINZENTO
                ),

                ft.Row([
                    campo_habito,
                    ft.IconButton(
                        icon=ft.Icons.ADD_CIRCLE,
                        icon_color=VERMELHO,
                        icon_size=34,
                        tooltip="Adicionar hábito",
                        on_click=adicionar_habito
                    )
                ])
            ]),

            ft.Text(
                f"Hoje: {habitos_concluidos_hoje()} de {len(habitos)} concluídos",
                size=17,
                weight=ft.FontWeight.BOLD,
                color=TEXTO
            ),

            *lista
        ]

        page.update()

    # TÉNIS

    def adicionar_tenis(e):
        nome = campo_nome.value.strip()

        if not nome:
            campo_nome.error_text = "Escreve o nome dos ténis."
            page.update()
            return

        if nome.lower() in [t.lower() for t in tenis]:
            campo_nome.error_text = "Já adicionaste este par."
            page.update()
            return

        tenis.append(nome)
        campo_nome.value = ""
        campo_nome.error_text = None

        guardar_dados()
        mostrar_tenis()

    def selecionar_tenis(e):
        hoje = date.today().isoformat()
        utilizacao[hoje] = e.control.data

        guardar_dados()
        mostrar_tenis()

    def mostrar_tenis():
        par_escolhido = obter_tenis_de_hoje()
        lista = []

        for nome in tenis:
            escolhido = nome == par_escolhido

            lista.append(
                ft.Container(
                    content=ft.Row([
                        ft.Column([
                            ft.Text(
                                nome,
                                weight=ft.FontWeight.BOLD,
                                color=TEXTO
                            ),
                            ft.Text(
                                "Usados hoje" if escolhido
                                else "Disponível",
                                size=12,
                                color=CINZENTO
                            )
                        ], expand=True, spacing=3),

                        ft.TextButton(
                            "Escolhido ✓" if escolhido else "Escolher",
                            data=nome,
                            on_click=selecionar_tenis,
                            style=ft.ButtonStyle(
                                color=BRANCO if escolhido else VERMELHO,
                                bgcolor=VERMELHO if escolhido else "#FCEBED"
                            )
                        )
                    ]),
                    bgcolor=BRANCO,
                    padding=14,
                    border_radius=14
                )
            )

        if not tenis:
            lista.append(
                ft.Text(
                    "Ainda não adicionaste ténis.",
                    color=CINZENTO
                )
            )

        conteudo.controls = [
            ft.Text(
                "Os meus ténis",
                size=28,
                weight=ft.FontWeight.BOLD,
                color=TEXTO
            ),

            ft.Text(
                "Organiza os teus pares e escolhe o que usas.",
                color=CINZENTO
            ),

            criar_cartao([
                ft.Text(
                    "ADICIONAR PAR",
                    size=12,
                    weight=ft.FontWeight.BOLD,
                    color=CINZENTO
                ),

                ft.Row([
                    campo_nome,
                    ft.IconButton(
                        icon=ft.Icons.ADD_CIRCLE,
                        icon_color=VERMELHO,
                        icon_size=34,
                        tooltip="Adicionar ténis",
                        on_click=adicionar_tenis
                    )
                ])
            ]),

            ft.Text(
                f"A minha coleção · {len(tenis)} pares",
                size=18,
                weight=ft.FontWeight.BOLD,
                color=TEXTO
            ),

            *lista
        ]

        page.update()

    # CALENDÁRIO

    def selecionar_data(dia):
        nonlocal data_selecionada
        data_selecionada = dia
        mostrar_calendario()

    def mudar_mes(direcao):
        nonlocal mes_visivel, data_selecionada

        ano = mes_visivel.year
        mes = mes_visivel.month + direcao

        if mes > 12:
            mes = 1
            ano += 1
        elif mes < 1:
            mes = 12
            ano -= 1

        mes_visivel = date(ano, mes, 1)
        data_selecionada = mes_visivel

        mostrar_calendario()

    def mostrar_calendario():
        nomes_meses = [
            "Janeiro", "Fevereiro", "Março", "Abril",
            "Maio", "Junho", "Julho", "Agosto",
            "Setembro", "Outubro", "Novembro", "Dezembro"
        ]

        hoje = date.today()

        semanas = calendar.monthcalendar(
            mes_visivel.year,
            mes_visivel.month
        )

        grelha = []

        grelha.append(
            ft.Row([
                ft.Container(
                    content=ft.Text(
                        nome,
                        size=11,
                        color=CINZENTO,
                        weight=ft.FontWeight.BOLD,
                        text_align=ft.TextAlign.CENTER
                    ),
                    expand=1
                )
                for nome in ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
            ], spacing=2)
        )

        for semana in semanas:
            botoes = []

            for numero in semana:
                if numero == 0:
                    botoes.append(
                        ft.Container(expand=1, height=45)
                    )
                    continue

                dia = date(
                    mes_visivel.year,
                    mes_visivel.month,
                    numero
                )

                chave = dia.isoformat()

                tem_atividade = (
                    any(chave in h["concluidos"] for h in habitos)
                    or chave in utilizacao
                )

                selecionado = dia == data_selecionada

                texto_dia = str(numero)

                if tem_atividade:
                    texto_dia += " •"

                botoes.append(
                    ft.Container(
                        content=ft.TextButton(
                            texto_dia,
                            on_click=lambda e, d=dia:
                                selecionar_data(d),
                            style=ft.ButtonStyle(
                                color=BRANCO if selecionado else TEXTO,
                                bgcolor=(
                                    VERMELHO if selecionado
                                    else "#E6F3E9" if tem_atividade
                                    else "#F5F5F5"
                                ),
                                padding=5
                            )
                        ),
                        expand=1,
                        height=45
                    )
                )

            grelha.append(
                ft.Row(botoes, spacing=2)
            )

        # INFORMAÇÃO DO DIA
        chave_escolhida = data_selecionada.isoformat()

        informacao = [
            ft.Text(
                data_selecionada.strftime("%d/%m/%Y"),
                size=21,
                weight=ft.FontWeight.BOLD,
                color=TEXTO
            )
        ]

        if data_selecionada > hoje:
            informacao.append(
                ft.Text(
                    "Este dia ainda não chegou.",
                    color=CINZENTO
                )
            )

        else:
            informacao.append(
                ft.Text(
                    "HÁBITOS",
                    size=12,
                    weight=ft.FontWeight.BOLD,
                    color=CINZENTO
                )
            )

            if not habitos:
                informacao.append(
                    ft.Text("Ainda não tens hábitos criados.",
                            color=CINZENTO)
                )

            for habito in habitos:
                feito = chave_escolhida in habito["concluidos"]

                informacao.append(
                    ft.Row([
                        ft.Text(
                            habito["nome"],
                            expand=True,
                            color=TEXTO
                        ),

                        ft.Text(
                            "✓ Concluído" if feito else "✗ Por cumprir",
                            color="#278447" if feito else VERMELHO,
                            size=12,
                            weight=ft.FontWeight.BOLD
                        )
                    ])
                )

            informacao.append(ft.Divider())

            par = utilizacao.get(
                chave_escolhida,
                "Nenhum par registado."
            )

            informacao.append(
                ft.Text(
                    "TÉNIS",
                    size=12,
                    weight=ft.FontWeight.BOLD,
                    color=CINZENTO
                )
            )

            informacao.append(
                ft.Text(par, color=TEXTO)
            )

        conteudo.controls = [
            ft.Text(
                "O meu calendário",
                size=28,
                weight=ft.FontWeight.BOLD,
                color=TEXTO
            ),

            ft.Text(
                "Consulta o teu histórico diário.",
                color=CINZENTO
            ),

            criar_cartao([
                ft.Row([
                    ft.IconButton(
                        icon=ft.Icons.CHEVRON_LEFT,
                        icon_color=VERMELHO,
                        on_click=lambda e: mudar_mes(-1)
                    ),

                    ft.Text(
                        f"{nomes_meses[mes_visivel.month - 1]} {mes_visivel.year}",
                        size=18,
                        weight=ft.FontWeight.BOLD,
                        color=TEXTO,
                        text_align=ft.TextAlign.CENTER,
                        expand=True
                    ),

                    ft.IconButton(
                        icon=ft.Icons.CHEVRON_RIGHT,
                        icon_color=VERMELHO,
                        on_click=lambda e: mudar_mes(1)
                    )
                ]),

                *grelha,

                ft.Row([
                    ft.Text("●", color="#278447"),
                    ft.Text(
                        "Dia com atividade",
                        size=12,
                        color=CINZENTO
                    )
                ])
            ]),

            criar_cartao(informacao)
        ]

        page.update()

    # NAVEGAÇÃO

    botoes_navegacao = {}

    def criar_botao_navegacao(nome):
        botao = ft.TextButton(
            nome,
            on_click=lambda e: mudar_pagina(nome),
            style=ft.ButtonStyle(
                color=BRANCO if nome == "Início" else "#FCEBED",
                bgcolor=VERMELHO if nome == "Início" else None,
                padding=10
            )
        )

        botoes_navegacao[nome] = botao
        return botao

    def atualizar_navegacao():
        for nome, botao in botoes_navegacao.items():
            ativo = nome == pagina_atual

            botao.style = ft.ButtonStyle(
                color=BRANCO if ativo else "#FCEBED",
                bgcolor=VERMELHO if ativo else None,
                padding=10
            )

        page.update()

    # CABEÇALHO

    barra = ft.Container(
        bgcolor=BRANCO,
        padding=16,
        content=ft.Column([
            ft.Row([
                ft.Text(
                    "365",
                    size=28,
                    weight=ft.FontWeight.BOLD,
                    color=VERMELHO
                ),
                ft.Text(
                    "DAY",
                    size=28,
                    weight=ft.FontWeight.BOLD,
                    color=TEXTO
                )
            ], spacing=0),

            ft.Text(
                "A tua evolução, todos os dias.",
                size=12,
                color=CINZENTO
            ),

            ft.Row([
                criar_botao_navegacao("Início"),
                criar_botao_navegacao("Hábitos"),
                criar_botao_navegacao("Ténis"),
                criar_botao_navegacao("Calendário")
            ], spacing=3, scroll=ft.ScrollMode.AUTO)
        ], spacing=5)
    )

    # MONTAR A APLICAÇÃO

    page.add(
        barra,

        ft.Container(
            content=conteudo,
            padding=20,
            expand=True
        )
    )

    mostrar_inicio()


ft.run(main)
