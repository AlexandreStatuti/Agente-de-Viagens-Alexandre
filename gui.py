"""
Interface Gráfica (GUI) para o Agente de Busca de Voos Baratos.
Usa Tkinter e ttk com um design premium Dark Mode.
"""

import sys
import os
import json
import threading
from datetime import date, datetime, timedelta
import tkinter as tk
from tkinter import ttk, messagebox
import webbrowser

from models import SearchQuery, CabinClass
from providers.mock_provider import MockFlightProvider
from search_engine import SearchEngine
from browser import abrir_google_flights, construir_url_google_flights
from config import GUI_CORES, EMOJIS, AIRPORTS_FILE


class FlightSearchApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Agente de Busca de Voos Baratos")
        self.root.geometry("1100x700")
        self.root.configure(bg=GUI_CORES["fundo"])
        
        # Minimizar tamanho da janela
        self.root.minsize(1000, 650)

        # Carregar aeroportos
        self.aeroportos = self._carregar_aeroportos()

        # Configurar estilos customizados
        self._configurar_estilos()

        # Inicializar engine de busca
        self.provider = MockFlightProvider()
        self.engine = SearchEngine(self.provider)

        # Variável para armazenar o último resultado da busca
        self.ultimo_resultado = None

        # Construir layout
        self._construir_interface()

    def _carregar_aeroportos(self) -> dict:
        """Carrega base de aeroportos do arquivo local."""
        try:
            # Lida com caminhos corretos quando compilado com PyInstaller
            if hasattr(sys, '_MEIPASS'):
                caminho = os.path.join(sys._MEIPASS, 'airports.json')
            else:
                caminho = AIRPORTS_FILE
            
            with open(caminho, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            # Retorno básico se falhar
            return {"GRU": {"cidade": "São Paulo"}, "GIG": {"cidade": "Rio de Janeiro"}}

    def _obter_cidade(self, codigo: str) -> str:
        """Retorna cidade do aeroporto ou o próprio código."""
        return self.aeroportos.get(codigo.upper(), {}).get("cidade", codigo.upper())

    def _configurar_estilos(self):
        """Define o estilo visual dos componentes para o Dark Mode."""
        style = ttk.Style()
        style.theme_use("clam")

        # Configurações globais de estilo do Dark Mode
        style.configure(".", bg=GUI_CORES["fundo"], fg=GUI_CORES["texto"])
        
        # Frames
        style.configure("TFrame", background=GUI_CORES["fundo"])
        style.configure("Card.TFrame", background=GUI_CORES["fundo_card"], relief="flat")
        
        # Labels
        style.configure("TLabel", background=GUI_CORES["fundo"], foreground=GUI_CORES["texto"], font=("Segoe UI", 10))
        style.configure("Card.TLabel", background=GUI_CORES["fundo_card"], foreground=GUI_CORES["texto"], font=("Segoe UI", 10))
        style.configure("Titulo.TLabel", background=GUI_CORES["fundo_card"], foreground=GUI_CORES["texto"], font=("Segoe UI", 16, "bold"))
        style.configure("Subtitulo.TLabel", background=GUI_CORES["fundo_card"], foreground=GUI_CORES["texto_secundario"], font=("Segoe UI", 9, "italic"))
        style.configure("Secao.TLabel", background=GUI_CORES["fundo"], foreground=GUI_CORES["primaria"], font=("Segoe UI", 12, "bold"))
        style.configure("Destaque.TLabel", background=GUI_CORES["fundo_card"], foreground=GUI_CORES["sucesso"], font=("Segoe UI", 11, "bold"))

        # Combobox e Entries
        style.configure("TEntry", fieldbackground=GUI_CORES["fundo_card"], foreground=GUI_CORES["texto"], bordercolor=GUI_CORES["borda"])
        style.configure("TCombobox", fieldbackground=GUI_CORES["fundo_card"], foreground=GUI_CORES["texto"], bordercolor=GUI_CORES["borda"])
        style.map("TCombobox", fieldbackground=[("readonly", GUI_CORES["fundo_card"])], foreground=[("readonly", GUI_CORES["texto"])])

        # Checkbutton
        style.configure("TCheckbutton", background=GUI_CORES["fundo"], foreground=GUI_CORES["texto"], font=("Segoe UI", 10))
        style.map("TCheckbutton", background=[("active", GUI_CORES["fundo"])], foreground=[("active", GUI_CORES["texto"])])

        # Botões customizados
        style.configure("Primario.TButton", background=GUI_CORES["primaria"], foreground=GUI_CORES["texto"], font=("Segoe UI", 10, "bold"), borderwidth=0, focuscolor=GUI_CORES["primaria"])
        style.map("Primario.TButton", background=[("active", GUI_CORES["primaria_hover"]), ("pressed", GUI_CORES["primaria_hover"])])

        style.configure("Sucesso.TButton", background=GUI_CORES["sucesso"], foreground=GUI_CORES["texto"], font=("Segoe UI", 10, "bold"), borderwidth=0)
        style.map("Sucesso.TButton", background=[("active", GUI_CORES["sucesso_hover"]), ("pressed", GUI_CORES["sucesso_hover"])])

        style.configure("Secundario.TButton", background=GUI_CORES["borda"], foreground=GUI_CORES["texto"], font=("Segoe UI", 10))
        style.map("Secundario.TButton", background=[("active", GUI_CORES["fundo_card"])])

        # Tabela (Treeview)
        style.configure("Treeview", background=GUI_CORES["fundo_card"], foreground=GUI_CORES["texto"], fieldbackground=GUI_CORES["fundo_card"], bordercolor=GUI_CORES["borda"], rowheight=30, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", background=GUI_CORES["borda"], foreground=GUI_CORES["texto"], font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[("selected", GUI_CORES["primaria"])], foreground=[("selected", GUI_CORES["texto"])])

    def _construir_interface(self):
        """Monta a estrutura de grids, inputs e painéis."""
        # ═══════════════════════════════════════════════════════════════
        # 1. CABEÇALHO (BANNER)
        # ═══════════════════════════════════════════════════════════════
        header_frame = ttk.Frame(self.root, style="Card.TFrame")
        header_frame.pack(fill="x", padx=10, pady=10)

        lbl_titulo = ttk.Label(header_frame, text="🛫 AGENTE DE BUSCA DE VOOS", style="Titulo.TLabel")
        lbl_titulo.pack(anchor="w", padx=15, pady=(10, 2))
        
        lbl_sub = ttk.Label(header_frame, text="Encontre passagens baratas e explore datas flexíveis de forma inteligente", style="Subtitulo.TLabel")
        lbl_sub.pack(anchor="w", padx=15, pady=(0, 10))

        # Painel Principal (Esquerda: Formulário | Direita: Resultados)
        main_pane = ttk.Frame(self.root)
        main_pane.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # ═══════════════════════════════════════════════════════════════
        # 2. COLUNA ESQUERDA: FORMULÁRIO
        # ═══════════════════════════════════════════════════════════════
        form_frame = ttk.Frame(main_pane, width=300)
        form_frame.pack(side="left", fill="y", padx=(0, 10))
        form_frame.pack_propagate(False) # Forçar largura fixa

        # Título da seção
        lbl_secao = ttk.Label(form_frame, text="Parâmetros da Busca", style="Secao.TLabel")
        lbl_secao.pack(anchor="w", pady=(0, 15))

        # Origem
        ttk.Label(form_frame, text="Aeroporto Origem (IATA):").pack(anchor="w", pady=(5, 2))
        self.entry_origem = ttk.Entry(form_frame, font=("Segoe UI", 10))
        self.entry_origem.insert(0, "GRU")
        self.entry_origem.pack(fill="x", pady=(0, 10))

        # Destino
        ttk.Label(form_frame, text="Aeroporto Destino (IATA):").pack(anchor="w", pady=(5, 2))
        self.entry_destino = ttk.Entry(form_frame, font=("Segoe UI", 10))
        self.entry_destino.insert(0, "GIG")
        self.entry_destino.pack(fill="x", pady=(0, 10))

        # Data Ida
        ttk.Label(form_frame, text="Data de Ida (AAAA-MM-DD):").pack(anchor="w", pady=(5, 2))
        self.entry_data_ida = ttk.Entry(form_frame, font=("Segoe UI", 10))
        # Sugerir data 30 dias no futuro
        data_sugerida_ida = date.today() + timedelta(days=30)
        self.entry_data_ida.insert(0, data_sugerida_ida.isoformat())
        self.entry_data_ida.pack(fill="x", pady=(0, 10))

        # Data Volta
        ttk.Label(form_frame, text="Data de Volta (Opcional):").pack(anchor="w", pady=(5, 2))
        self.entry_data_volta = ttk.Entry(form_frame, font=("Segoe UI", 10))
        self.entry_data_volta.pack(fill="x", pady=(0, 10))

        # Passageiros e Classe
        grid_pass = ttk.Frame(form_frame)
        grid_pass.pack(fill="x", pady=(0, 10))

        # Passageiros
        ttk.Label(grid_pass, text="Passageiros:").grid(row=0, column=0, sticky="w", pady=(0, 2))
        self.spin_pass = ttk.Spinbox(grid_pass, from_=1, to=9, width=5, font=("Segoe UI", 10))
        self.spin_pass.set(1)
        self.spin_pass.grid(row=1, column=0, sticky="w", padx=(0, 10))

        # Classe
        ttk.Label(grid_pass, text="Classe:").grid(row=0, column=1, sticky="w", pady=(0, 2))
        self.combo_classe = ttk.Combobox(
            grid_pass, 
            values=[c.value for c in CabinClass], 
            state="readonly", 
            width=15, 
            font=("Segoe UI", 10)
        )
        self.combo_classe.set(CabinClass.ECONOMICA.value)
        self.combo_classe.grid(row=1, column=1, sticky="w")

        # Datas Flexíveis
        self.var_flexivel = tk.BooleanVar(value=False)
        self.chk_flexivel = ttk.Checkbutton(
            form_frame, 
            text="Buscar datas flexíveis (±3 dias)", 
            variable=self.var_flexivel
        )
        self.chk_flexivel.pack(anchor="w", pady=(5, 15))

        # Botão de Ação: Buscar
        self.btn_buscar = ttk.Button(
            form_frame, 
            text="🔍 BUSCAR VOOS", 
            style="Primario.TButton", 
            command=self._iniciar_busca
        )
        self.btn_buscar.pack(fill="x", ipady=8, pady=(0, 10))

        # Botão de Ação: Modo Web Browser
        self.btn_browser = ttk.Button(
            form_frame, 
            text="🌍 ABRIR NO NAVEGADOR", 
            style="Sucesso.TButton", 
            command=self._abrir_no_navegador
        )
        self.btn_browser.pack(fill="x", ipady=8, pady=(0, 10))

        # Botão de Ação: Ver Aeroportos
        self.btn_aeroportos = ttk.Button(
            form_frame, 
            text="📋 LISTAR AEROPORTOS", 
            style="Secundario.TButton", 
            command=self._exibir_janela_aeroportos
        )
        self.btn_aeroportos.pack(fill="x", ipady=5)

        # ═══════════════════════════════════════════════════════════════
        # 3. COLUNA DIREITA: RESULTADOS
        # ═══════════════════════════════════════════════════════════════
        results_frame = ttk.Frame(main_pane)
        results_frame.pack(side="right", fill="both", expand=True)

        # Sumário da Rota pesquisada
        self.lbl_sumario = ttk.Label(
            results_frame, 
            text="Preencha os campos à esquerda e clique em Buscar Voos", 
            font=("Segoe UI", 11, "bold")
        )
        self.lbl_sumario.pack(anchor="w", pady=(0, 10))

        # Frame para calendário de preços flexíveis (será mostrado dinamicamente)
        self.flex_frame = ttk.Frame(results_frame)
        self.flex_frame.pack(fill="x", pady=(0, 10))

        # Tabela de voos
        self.tree = ttk.Treeview(
            results_frame, 
            columns=("ranking", "companhia", "voo", "partida", "chegada", "duracao", "paradas", "preco"), 
            show="headings"
        )
        
        # Cabeçalhos
        self.tree.heading("ranking", text="#")
        self.tree.heading("companhia", text="Companhia")
        self.tree.heading("voo", text="Voo")
        self.tree.heading("partida", text="Partida")
        self.tree.heading("chegada", text="Chegada")
        self.tree.heading("duracao", text="Duração")
        self.tree.heading("paradas", text="Paradas")
        self.tree.heading("preco", text="Preço")

        # Ajuste de largura das colunas
        self.tree.column("ranking", width=40, anchor="center")
        self.tree.column("companhia", width=120, anchor="w")
        self.tree.column("voo", width=80, anchor="center")
        self.tree.column("partida", width=80, anchor="center")
        self.tree.column("chegada", width=80, anchor="center")
        self.tree.column("duracao", width=90, anchor="center")
        self.tree.column("paradas", width=110, anchor="center")
        self.tree.column("preco", width=120, anchor="e")

        self.tree.pack(fill="both", expand=True)

        # Barra de rolagem
                
        scrollbar = ttk.Scrollbar(results_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Empacotar primeiro a barra de rolagem na direita da tela
        scrollbar.pack(side="right", fill="y")
        
        # Depois empacotar a tabela ocupando todo o espaço restante na esquerda
        self.tree.pack(fill="both", expand=True)

        # Label de rodapé/status
        self.lbl_status = ttk.Label(results_frame, text="", style="Subtitulo.TLabel")
        self.lbl_status.pack(anchor="w", pady=(10, 0))

    # ═══════════════════════════════════════════════════════════════
    # LÓGICA DE EXECUÇÃO
    # ═══════════════════════════════════════════════════════════════

    def _iniciar_busca(self):
        """Inicia a busca em uma thread separada para não travar a interface gráfica."""
        # Pegar e validar dados
        origem = self.entry_origem.get().upper().strip()
        destino = self.entry_destino.get().upper().strip()
        data_ida_str = self.entry_data_ida.get().strip()
        data_volta_str = self.entry_data_volta.get().strip()
        passageiros = int(self.spin_pass.get())
        flexivel = self.var_flexivel.get()

        if len(origem) != 3 or len(destino) != 3:
            messagebox.showerror("Erro de Validação", "Os códigos IATA dos aeroportos devem ter exatamente 3 letras.")
            return

        if origem == destino:
            messagebox.showerror("Erro de Validação", "O aeroporto de origem não pode ser igual ao de destino.")
            return

        try:
            dt_ida = datetime.strptime(data_ida_str, "%Y-%m-%d").date()
            if dt_ida < date.today():
                messagebox.showerror("Erro de Validação", "A data de ida não pode ser anterior a hoje.")
                return
        except ValueError:
            messagebox.showerror("Erro de Validação", "Data de ida inválida. Use o formato AAAA-MM-DD (ex: 2026-07-15).")
            return

        dt_volta = None
        if data_volta_str:
            try:
                dt_volta = datetime.strptime(data_volta_str, "%Y-%m-%d").date()
                if dt_volta <= dt_ida:
                    messagebox.showerror("Erro de Validação", "A data de volta deve ser posterior à data de ida.")
                    return
            except ValueError:
                messagebox.showerror("Erro de Validação", "Data de volta inválida. Use o formato AAAA-MM-DD.")
                return

        # Montar Query
        query = SearchQuery(
            origem=origem,
            destino=destino,
            data_ida=dt_ida,
            data_volta=dt_volta,
            passageiros=passageiros,
            flexivel=flexivel,
        )

        # Alterar botão para indicativo de loading
        self.btn_buscar.configure(state="disabled", text="⏳ BUSCANDO VOOS...")

        # Iniciar thread
        threading.Thread(target=self._executar_busca, args=(query,), daemon=True).start()

    def _executar_busca(self, query: SearchQuery):
        """Busca os voos (executado na thread de background)."""
        try:
            resultado = self.engine.buscar(query)
            # Atualizar GUI na thread principal
            self.root.after(0, self._renderizar_resultados, resultado)
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Erro na Busca", f"Ocorreu um erro ao buscar os voos: {e}"))
            self.root.after(0, lambda: self.btn_buscar.configure(state="normal", text="🔍 BUSCAR VOOS"))

    def _renderizar_resultados(self, resultado: SearchResult):
        """Atualiza a tabela e exibe o calendário se a busca for flexível."""
        self.ultimo_resultado = resultado
        
        # Restaurar botão de busca
        self.btn_buscar.configure(state="normal", text="🔍 BUSCAR VOOS")

        # Atualizar sumário da rota
        orig_city = self._obter_cidade(resultado.query.origem)
        dest_city = self._obter_cidade(resultado.query.destino)
        data_ida_f = resultado.query.data_ida.strftime('%d/%m/%Y')
        tipo = f"Ida e Volta ({resultado.query.data_volta.strftime('%d/%m/%Y')})" if resultado.query.data_volta else "Só Ida"
        
        sumario_text = f"✈️ {orig_city} ({resultado.query.origem}) ➜ {dest_city} ({resultado.query.destino})  |  📅 {data_ida_f} ({tipo})"
        self.lbl_sumario.configure(text=sumario_text)

        # Limpar tabela anterior
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Limpar calendário de preços anterior
        for widget in self.flex_frame.winfo_children():
            widget.destroy()

        if not resultado.voos:
            messagebox.showinfo("Resultados", "Nenhum voo encontrado para os filtros selecionados.")
            self.lbl_status.configure(text="Nenhum resultado.")
            return

        # Inserir novos voos na tabela
        for idx, voo in enumerate(resultado.voos, 1):
            paradas_text = "Direto" if voo.paradas == 0 else f"{voo.paradas} parada(s)"
            
            # Tags para colorir linhas alternadas
            tag = "par" if idx % 2 == 0 else "impar"
            if idx == 1:
                tag = "mais_barato"

            self.tree.insert(
                "", 
                "end", 
                values=(
                    f"🏆" if idx == 1 else idx,
                    voo.companhia_principal,
                    voo.numero_voo_principal,
                    voo.horario_partida.strftime("%H:%M"),
                    voo.horario_chegada.strftime("%H:%M"),
                    voo.duracao_total_formatada,
                    paradas_text,
                    voo.preco_formatado
                ),
                tags=(tag,)
            )

        # Aplicar cores das tags da tabela
        self.tree.tag_configure("impar", background=GUI_CORES["fundo_card"])
        self.tree.tag_configure("par", background=GUI_CORES["fundo"])
        self.tree.tag_configure("mais_barato", background="#064e3b", foreground="#a7f3d0") # Verde escuro de destaque

        # Atualizar status
        self.lbl_status.configure(text=f"📊 {len(resultado.voos)} voo(s) exibidos  |  ⏱️ Busca em {resultado.tempo_busca_segundos}s  |  Fonte: {resultado.voos[0].provedor}")

        # Se busca flexível, renderizar o "calendário de preços"
        if resultado.query.flexivel and resultado.precos_por_data:
            self._renderizar_calendario_flexivel(resultado.precos_por_data, resultado.query.data_ida)

    def _renderizar_calendario_flexivel(self, precos_por_data: list, data_original: date):
        """Renderiza cards com datas alternativas e preços."""
        # Frame container
        lbl_titulo_cal = ttk.Label(
            self.flex_frame, 
            text="📅 Preços em Datas Flexíveis (Selecione um dia para ver os voos):", 
            font=("Segoe UI", 10, "bold"),
            foreground=GUI_CORES["texto_secundario"]
        )
        lbl_titulo_cal.pack(anchor="w", pady=(5, 5))

        cards_container = ttk.Frame(self.flex_frame)
        cards_container.pack(fill="x")

        precos = [dp.preco_minimo for dp in precos_por_data]
        p_min, p_max = min(precos), max(precos)

        for dp in precos_por_data:
            # Classificar preço para decidir cor do texto/card
            if p_max == p_min:
                color = GUI_CORES["sucesso"]
            else:
                pct = (dp.preco_minimo - p_min) / (p_max - p_min)
                if pct <= 0.33:
                    color = GUI_CORES["sucesso"]
                elif pct <= 0.66:
                    color = GUI_CORES["alerta"]
                else:
                    color = GUI_CORES["erro"]

            # Dia da semana em PT-BR
            dias_semana = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
            dia_semana_nome = dias_semana[dp.data.weekday()]

            borda_style = "2" if dp.data == data_original else "1"
            bg_card = "#223147" if dp.data == data_original else GUI_CORES["fundo_card"]

            # Card individual
            card = tk.Frame(
                cards_container, 
                bg=bg_card, 
                highlightbackground=color if dp.data == data_original else GUI_CORES["borda"], 
                highlightthickness=borda_style,
                bd=0,
                cursor="hand2"
            )
            card.pack(side="left", fill="both", expand=True, padx=4, pady=2)

            # Labels internas
            lbl_data = tk.Label(
                card, 
                text=f"{dia_semana_nome} {dp.data.strftime('%d/%m')}", 
                bg=bg_card, 
                fg=GUI_CORES["texto"] if dp.data == data_original else GUI_CORES["texto_secundario"],
                font=("Segoe UI", 9, "bold" if dp.data == data_original else "normal")
            )
            lbl_data.pack(pady=(5, 2))

            lbl_preco = tk.Label(
                card, 
                text=f"R$ {dp.preco_minimo:,.0f}", 
                bg=bg_card, 
                fg=color, 
                font=("Segoe UI", 10, "bold")
            )
            lbl_preco.pack(pady=(0, 2))

            lbl_quantidade = tk.Label(
                card, 
                text=f"{dp.quantidade_voos} voos", 
                bg=bg_card, 
                fg=GUI_CORES["texto_secundario"], 
                font=("Segoe UI", 8)
            )
            lbl_quantidade.pack(pady=(0, 5))

            # Ao clicar no card, realiza uma nova busca simples daquela data
            card.bind("<Button-1>", lambda event, d=dp.data: self._buscar_data_especifica(d))
            lbl_data.bind("<Button-1>", lambda event, d=dp.data: self._buscar_data_especifica(d))
            lbl_preco.bind("<Button-1>", lambda event, d=dp.data: self._buscar_data_especifica(d))
            lbl_quantidade.bind("<Button-1>", lambda event, d=dp.data: self._buscar_data_especifica(d))

    def _buscar_data_especifica(self, nova_data: date):
        """Atualiza o formulário com a nova data e dispara a busca simples."""
        self.entry_data_ida.delete(0, tk.END)
        self.entry_data_ida.insert(0, nova_data.isoformat())
        self.var_flexivel.set(False)
        self._iniciar_busca()

    def _abrir_no_navegador(self):
        """Abre o Google Flights no navegador do usuário."""
        origem = self.entry_origem.get().upper().strip()
        destino = self.entry_destino.get().upper().strip()
        data_ida_str = self.entry_data_ida.get().strip()
        data_volta_str = self.entry_data_volta.get().strip()

        if len(origem) != 3 or len(destino) != 3:
            messagebox.showerror("Erro", "Preencha a origem e o destino corretos primeiro.")
            return

        try:
            dt_ida = datetime.strptime(data_ida_str, "%Y-%m-%d").date()
        except ValueError:
            messagebox.showerror("Erro", "Data de ida inválida.")
            return

        dt_volta = None
        if data_volta_str:
            try:
                dt_volta = datetime.strptime(data_volta_str, "%Y-%m-%d").date()
            except ValueError:
                pass

        abrir_google_flights(
            origem=origem,
            destino=destino,
            data_ida=dt_ida,
            data_volta=dt_volta
        )

    def _exibir_janela_aeroportos(self):
        """Abre uma nova janela pop-up listando os aeroportos cadastrados."""
        janela = tk.Toplevel(self.root)
        janela.title("Aeroportos Disponíveis")
        janela.geometry("600x450")
        janela.configure(bg=GUI_CORES["fundo"])

        # Grid Header
        lbl = ttk.Label(
            janela, 
            text="🌍 Códigos de Aeroportos Cadastrados", 
            font=("Segoe UI", 12, "bold"),
            foreground=GUI_CORES["primaria"]
        )
        lbl.pack(pady=10)

        # Tabela interna
        tree = ttk.Treeview(
            janela, 
            columns=("codigo", "cidade", "estado", "nome"), 
            show="headings", 
            height=12
        )
        tree.heading("codigo", text="IATA")
        tree.heading("cidade", text="Cidade")
        tree.heading("estado", text="Estado")
        tree.heading("nome", text="Nome Completo")

        tree.column("codigo", width=60, anchor="center")
        tree.column("cidade", width=140, anchor="w")
        tree.column("estado", width=60, anchor="center")
        tree.column("nome", width=300, anchor="w")

        tree.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        scrollbar = ttk.Scrollbar(tree, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        # Popular tabela
        for codigo, info in sorted(self.aeroportos.items()):
            tree.insert(
                "", 
                "end", 
                values=(codigo, info["cidade"], info["estado"], info["nome"])
            )


def rodar_gui():
    """Inicializa a GUI."""
    root = tk.Tk()
    app = FlightSearchApp(root)
    root.mainloop()


if __name__ == "__main__":
    rodar_gui()
