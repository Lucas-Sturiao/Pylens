import customtkinter as ctk
from tkinter import filedialog
from tkinterdnd2 import TkinterDnD, DND_FILES
import os
import ocrmypdf
import threading
import logging
import time

class CTk_DnD(ctk.CTk, TkinterDnD.DnDWrapper):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.TkdndVersion = TkinterDnD._require(self)

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class TextboxLogHandler(logging.Handler):
    def __init__(self, textbox):
        super().__init__()
        self.textbox = textbox

    def emit(self, record):
        msg = self.format(record)
        self.textbox.after(0, self._append_log, msg)

    def _append_log(self, msg):
        self.textbox.configure(state="normal")
        self.textbox.insert("end", msg + "\n")
        self.textbox.see("end")
        self.textbox.configure(state="disabled")

class AplicativoOCR(CTk_DnD):
    def __init__(self):
        super().__init__()

        self.title("Pylens")
        self.geometry("900x750")
        self.minsize(750, 600)
        
        self.fila_arquivos = []
        self.arquivos_concluidos = []
        self.em_execucao = False
        self.progresso_atual = 0

        self.frame_header = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_header.pack(side="top", fill="x", pady=(15, 5), padx=30)
        
        self.lbl_titulo = ctk.CTkLabel(self.frame_header, text="Conversor OCR", font=("Segoe UI", 28, "bold"))
        self.lbl_titulo.pack(anchor="w")

        self.area_dnd = ctk.CTkFrame(self, height=100, corner_radius=15, border_width=2, border_color="#3b8ed0", fg_color="#1f262a")
        self.area_dnd.pack(side="top", pady=5, padx=30, fill="x")
        self.area_dnd.pack_propagate(False)
        self.area_dnd.drop_target_register(DND_FILES)
        self.area_dnd.dnd_bind('<<Drop>>', self.ao_soltar_arquivos)
        
        self.btn_procurar = ctk.CTkButton(self.area_dnd, text="📂 Procurar Arquivos ou Arraste Aqui", command=self.procurar_arquivos, 
                                          fg_color="transparent", hover_color="#2b3b47", text_color="#3b8ed0", font=("Segoe UI", 16, "bold"))
        self.btn_procurar.pack(expand=True, fill="both", padx=10, pady=10)

        self.btn_iniciar = ctk.CTkButton(self, text="▶ Iniciar Processamento OCR", command=self.iniciar_processamento, state="disabled", 
                                         height=45, corner_radius=10, font=("Segoe UI", 16, "bold"), fg_color="#1f6aa5", hover_color="#144870")
        self.btn_iniciar.pack(side="bottom", fill="x", padx=30, pady=(15, 20))

        self.frame_progresso = ctk.CTkFrame(self, corner_radius=10, fg_color="#1a1a1a", border_width=1, border_color="#333333")
        self.frame_progresso.pack(side="bottom", fill="x", padx=30, pady=(10, 0))

        self.terminal_log = ctk.CTkTextbox(self.frame_progresso, height=80, fg_color="#000000", text_color="#00FF00", font=("Consolas", 12))
        self.terminal_log.pack(fill="x", padx=10, pady=(10, 5))
        self.terminal_log.insert("end", "Terminal de Processamento OCR aguardando...\n")
        self.terminal_log.configure(state="disabled")

        self.lbl_status = ctk.CTkLabel(self.frame_progresso, text="0%", font=("Segoe UI", 14, "bold"), text_color="#f39c12")
        self.lbl_status.pack(anchor="e", padx=15, pady=(0, 0))

        self.barra_progresso = ctk.CTkProgressBar(self.frame_progresso, mode="determinate", height=12, corner_radius=6, progress_color="#f39c12")
        self.barra_progresso.pack(fill="x", padx=10, pady=(0, 15))
        self.barra_progresso.set(0)

        self.frame_listas = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_listas.pack(side="top", fill="both", expand=True, padx=30, pady=5)
        self.frame_listas.columnconfigure(0, weight=1)
        self.frame_listas.columnconfigure(1, weight=1)

        self.scroll_espera = ctk.CTkScrollableFrame(self.frame_listas, label_text="⏳ Fila de Espera", label_font=("Segoe UI", 14, "bold"), corner_radius=15, fg_color="#242424")
        self.scroll_espera.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        self.scroll_concluidos = ctk.CTkScrollableFrame(self.frame_listas, label_text="✅ Processados", label_font=("Segoe UI", 14, "bold"), label_fg_color="#1e3d2f", corner_radius=15, fg_color="#242424")
        self.scroll_concluidos.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        self.configurar_logs()

    def encurtar_nome(self, nome, limite=40):
        if len(nome) > limite:
            return nome[:20] + "..." + nome[-15:]
        return nome

    def configurar_logs(self):
        logger = logging.getLogger('ocrmypdf')
        logger.setLevel(logging.INFO)
        if logger.hasHandlers():
            logger.handlers.clear()
        handler = TextboxLogHandler(self.terminal_log)
        handler.setFormatter(logging.Formatter('%(levelname)s: %(message)s'))
        logger.addHandler(handler)

    def ao_soltar_arquivos(self, event):
        import re
        caminhos = [g[0] or g[1] for g in re.findall(r'\{(.*?)\}|(\S+)', event.data) if g[0] or g[1]]
        self.adicionar_a_fila(caminhos)

    def procurar_arquivos(self):
        caminhos = filedialog.askopenfilenames(title="Selecione os PDFs", filetypes=[("PDFs", "*.pdf")])
        if caminhos: self.adicionar_a_fila(list(caminhos))

    def adicionar_a_fila(self, lista_caminhos):
        for caminho in lista_caminhos:
            if caminho.lower().endswith('.pdf') and caminho not in self.fila_arquivos:
                self.fila_arquivos.append(caminho)
        self.atualizar_interface_espera()
        if not self.em_execucao and self.fila_arquivos: self.btn_iniciar.configure(state="normal")

    def atualizar_interface_espera(self):
        for widget in self.scroll_espera.winfo_children(): widget.destroy()
        
        for caminho in self.fila_arquivos:
            nome = os.path.basename(caminho)
            nome_exibicao = self.encurtar_nome(nome)
            
            frame_item = ctk.CTkFrame(self.scroll_espera, fg_color="#333333", corner_radius=8)
            frame_item.pack(fill="x", pady=4, padx=5)
            
            btn_remover = ctk.CTkButton(frame_item, text="✕", width=35, height=35, fg_color="transparent", hover_color="#e74c3c", text_color="#e74c3c", font=("Segoe UI", 14, "bold"), command=lambda c=caminho: self.remover_da_fila(c))
            if self.em_execucao and caminho == self.fila_arquivos[0]: 
                btn_remover.configure(state="disabled", text_color="gray50")
            
            btn_remover.pack(side="right", padx=5, pady=5)
            
            ctk.CTkLabel(frame_item, text=nome_exibicao, anchor="w", font=("Segoe UI", 13)).pack(side="left", padx=15, pady=8, fill="x", expand=True)

    def atualizar_interface_concluidos(self):
        for widget in self.scroll_concluidos.winfo_children(): widget.destroy()
        
        for caminho_saida in self.arquivos_concluidos:
            nome = os.path.basename(caminho_saida)
            nome_exibicao = self.encurtar_nome(nome)
            
            frame_item = ctk.CTkFrame(self.scroll_concluidos, fg_color="#333333", corner_radius=8)
            frame_item.pack(fill="x", pady=4, padx=5)
            
            btn_abrir = ctk.CTkButton(frame_item, text="📄 Abrir", width=70, height=30, fg_color="#2ecc71", hover_color="#27ae60", font=("Segoe UI", 12, "bold"), text_color="black", command=lambda c=caminho_saida: os.startfile(c))
            
            btn_abrir.pack(side="right", padx=10, pady=5)
            
            ctk.CTkLabel(frame_item, text=nome_exibicao, anchor="w", font=("Segoe UI", 13)).pack(side="left", padx=15, pady=8, fill="x", expand=True)

    def remover_da_fila(self, caminho):
        if caminho in self.fila_arquivos:
            self.fila_arquivos.remove(caminho)
            self.atualizar_interface_espera()
            if not self.fila_arquivos and not self.em_execucao: self.btn_iniciar.configure(state="disabled")

    def iniciar_processamento(self):
        if not self.fila_arquivos or self.em_execucao: return
        self.em_execucao = True
        self.btn_iniciar.configure(state="disabled", text="⏳ Processando OCR...", fg_color="#d68910")
        
        self.terminal_log.configure(state="normal")
        self.terminal_log.delete("1.0", "end")
        self.terminal_log.configure(state="disabled")
        
        threading.Thread(target=self.processar_fila, daemon=True).start()
        threading.Thread(target=self.animar_barra_progresso, daemon=True).start()

    def animar_barra_progresso(self):
        self.progresso_atual = 0
        while self.em_execucao:
            if self.progresso_atual < 0.95:
                self.progresso_atual += 0.005
                self.after(0, self.barra_progresso.set, self.progresso_atual)
                self.after(0, self.lbl_status.configure, {"text": f"{int(self.progresso_atual * 100)}%"})
            time.sleep(0.5)

    def processar_fila(self):

        while self.fila_arquivos:
            caminho_entrada = self.fila_arquivos[0]
            nome_arquivo = os.path.basename(caminho_entrada)
            
            pasta_atual = os.path.dirname(caminho_entrada)
            nome_base, extensao = os.path.splitext(nome_arquivo)
            caminho_saida = os.path.join(pasta_atual, f"{nome_base}_pesquisavel{extensao}")

            self.after(0, self.atualizar_interface_espera)
            
            try:
                ocrmypdf.ocr(caminho_entrada, caminho_saida, language='por', skip_text=True, progress_bar=False)
                
                self.progresso_atual = 1.0
                self.after(0, self.barra_progresso.set, 1.0)
                self.after(0, self.lbl_status.configure, {"text": "100%"})
                time.sleep(0.5)
                
                self.after(0, self.sucesso_arquivo, caminho_entrada, caminho_saida)
            except Exception as e:
                self.terminal_log.configure(state="normal")
                self.terminal_log.insert("end", f"\nERRO FATAL: {e}\n")
                self.terminal_log.see("end")
                self.terminal_log.configure(state="disabled")
                self.after(0, self.erro_arquivo, caminho_entrada)

        self.after(0, self.finalizar_processamento)

    def sucesso_arquivo(self, entrada, saida):
        self.fila_arquivos.remove(entrada)
        self.arquivos_concluidos.append(saida)
        self.atualizar_interface_espera()
        self.atualizar_interface_concluidos()

    def erro_arquivo(self, entrada):
        self.fila_arquivos.remove(entrada)
        self.atualizar_interface_espera()

    def finalizar_processamento(self):
        self.em_execucao = False
        self.barra_progresso.set(0)
        self.lbl_status.configure(text="Concluído!", text_color="#2ecc71")
        self.btn_iniciar.configure(text="▶ Iniciar Processamento OCR", fg_color="#1f6aa5")
        if self.fila_arquivos:
            self.btn_iniciar.configure(state="normal")

if __name__ == "__main__":
    app = AplicativoOCR()
    app.mainloop()