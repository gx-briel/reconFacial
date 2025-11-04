import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import cv2
from PIL import Image, ImageTk
import json
import os
import threading
from face_recognition_system import FaceRecognitionSystem

class FaceRecognitionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Reconhecimento Facial")
        self.root.geometry("600x700")
        self.root.configure(bg='#2c3e50')
        
        # Inicializar sistema de reconhecimento facial
        self.face_system = FaceRecognitionSystem()
        
        # Variável para controlar a câmera
        self.camera_active = False
        self.cap = None
        
        self.setup_ui()
        
    def setup_ui(self):
        # Título
        title_label = tk.Label(
            self.root,
            text="Sistema de Reconhecimento Facial com IA",
            font=("Arial", 20, "bold"),
            bg='#2c3e50',
            fg='white',
            pady=30
        )
        title_label.pack()
        
        # Frame para botões
        button_frame = tk.Frame(self.root, bg='#2c3e50')
        button_frame.pack(pady=50)
        
        # Botão Cadastrar
        btn_cadastrar = tk.Button(
            button_frame,
            text="Cadastrar",
            font=("Arial", 16, "bold"),
            bg='#3498db',
            fg='white',
            width=20,
            height=3,
            command=self.cadastrar_rosto,
            cursor='hand2',
            relief=tk.RAISED,
            bd=3
        )
        btn_cadastrar.pack(pady=20)
        
        # Botão Reconhecer
        btn_reconhecer = tk.Button(
            button_frame,
            text="Reconhecer",
            font=("Arial", 16, "bold"),
            bg='#27ae60',
            fg='white',
            width=20,
            height=3,
            command=self.reconhecer_rosto,
            cursor='hand2',
            relief=tk.RAISED,
            bd=3
        )
        btn_reconhecer.pack(pady=20)
        
        # Botão Limpar Registros
        btn_limpar = tk.Button(
            button_frame,
            text="Limpar Registros",
            font=("Arial", 14, "bold"),
            bg='#e74c3c',
            fg='white',
            width=20,
            height=2,
            command=self.limpar_registros,
            cursor='hand2',
            relief=tk.RAISED,
            bd=3
        )
        btn_limpar.pack(pady=20)
        
        # Status label
        self.status_label = tk.Label(
            self.root,
            text="Selecione uma opção",
            font=("Arial", 12),
            bg='#2c3e50',
            fg='#ecf0f1',
            pady=20
        )
        self.status_label.pack()
        
    def cadastrar_rosto(self):
        """Abre janela para cadastrar novo rosto"""
        cadastro_window = tk.Toplevel(self.root)
        cadastro_window.title("Cadastrar Novo Rosto")
        cadastro_window.geometry("800x800")
        cadastro_window.configure(bg='#2c3e50')
        
        # Label de instruções
        instructions = tk.Label(
            cadastro_window,
            text="Posicione o rosto na câmera e pressione 'C' para capturar",
            font=("Arial", 14),
            bg='#2c3e50',
            fg='white',
            pady=10
        )
        instructions.pack()
        
        # Frame para vídeo
        video_frame = tk.Frame(cadastro_window, bg='#34495e')
        video_frame.pack(pady=20)
        
        video_label = tk.Label(video_frame, bg='#34495e')
        video_label.pack()
        
        # Status
        status_label = tk.Label(
            cadastro_window,
            text="Aguardando captura...",
            font=("Arial", 12),
            bg='#2c3e50',
            fg='#ecf0f1'
        )
        status_label.pack(pady=10)
        
        # Variáveis
        captured_image = None
        cap = cv2.VideoCapture(0)
        
        def update_frame():
            nonlocal captured_image
            ret, frame = cap.read()
            if ret:
                # Converter BGR para RGB
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                # Redimensionar para exibição
                display_frame = cv2.resize(rgb_frame, (640, 480))
                # Converter para formato PIL
                img = Image.fromarray(display_frame)
                imgtk = ImageTk.PhotoImage(image=img)
                video_label.imgtk = imgtk
                video_label.configure(image=imgtk)
                
                # Salvar frame atual
                captured_image = frame.copy()
                
                video_label.after(10, update_frame)
            else:
                status_label.config(text="Erro ao acessar câmera")
        
        def on_key_press(event):
            """Captura tecla 'C' ou 'c' pressionada"""
            if event.char.lower() == 'c':
                processar_cadastro(captured_image)
        
        # Vincular evento de teclado
        cadastro_window.bind('<KeyPress>', on_key_press)
        cadastro_window.focus_set()
        
        def processar_cadastro(image):
            cap.release()
            cv2.destroyAllWindows()
            
            # Criar janela para solicitar nome e CPF juntos
            input_window = tk.Toplevel(cadastro_window)
            input_window.title("Cadastrar Pessoa")
            input_window.geometry("400x250")
            input_window.configure(bg='#2c3e50')
            input_window.transient(cadastro_window)
            input_window.grab_set()
            
            # Centralizar janela
            input_window.update_idletasks()
            x = (input_window.winfo_screenwidth() // 2) - (400 // 2)
            y = (input_window.winfo_screenheight() // 2) - (200 // 2)
            input_window.geometry(f"400x250+{x}+{y}")
            
            # Variáveis para armazenar resultado
            resultado = {'nome': None, 'cpf': None, 'confirmado': False}
            
            # Label título
            title_label = tk.Label(
                input_window,
                text="Cadastrar Nova Pessoa",
                font=("Arial", 16, "bold"),
                bg='#2c3e50',
                fg='white',
                pady=10
            )
            title_label.pack()
            
            # Frame para campos
            fields_frame = tk.Frame(input_window, bg='#2c3e50')
            fields_frame.pack(pady=20)
            
            # Campo Nome
            nome_label = tk.Label(
                fields_frame,
                text="Nome:",
                font=("Arial", 12),
                bg='#2c3e50',
                fg='white',
                width=10,
                anchor='w'
            )
            nome_label.grid(row=0, column=0, padx=10, pady=5, sticky='w')
            
            nome_entry = tk.Entry(
                fields_frame,
                font=("Arial", 12),
                width=25
            )
            nome_entry.grid(row=0, column=1, padx=10, pady=5)
            nome_entry.focus()
            
            # Campo CPF
            cpf_label = tk.Label(
                fields_frame,
                text="CPF:",
                font=("Arial", 12),
                bg='#2c3e50',
                fg='white',
                width=10,
                anchor='w'
            )
            cpf_label.grid(row=1, column=0, padx=10, pady=5, sticky='w')
            
            cpf_entry = tk.Entry(
                fields_frame,
                font=("Arial", 12),
                width=25
            )
            cpf_entry.grid(row=1, column=1, padx=10, pady=5)
            
            def confirmar():
                nome = nome_entry.get().strip()
                cpf = cpf_entry.get().strip()
                
                if not nome:
                    messagebox.showwarning("Aviso", "Por favor, digite o nome.")
                    return
                
                if not cpf:
                    messagebox.showwarning("Aviso", "Por favor, digite o CPF.")
                    return
                
                resultado['nome'] = nome
                resultado['cpf'] = cpf
                resultado['confirmado'] = True
                input_window.destroy()
            
            def cancelar():
                input_window.destroy()
            
            # Botões
            buttons_frame = tk.Frame(input_window, bg='#2c3e50')
            buttons_frame.pack(pady=20)
            
            btn_confirmar = tk.Button(
                buttons_frame,
                text="Confirmar",
                font=("Arial", 12, "bold"),
                bg='#27ae60',
                fg='white',
                command=confirmar,
                width=12,
                cursor='hand2'
            )
            btn_confirmar.pack(side=tk.LEFT, padx=10)
            
            btn_cancelar = tk.Button(
                buttons_frame,
                text="Cancelar",
                font=("Arial", 12),
                bg='#e74c3c',
                fg='white',
                command=cancelar,
                width=12,
                cursor='hand2'
            )
            btn_cancelar.pack(side=tk.LEFT, padx=10)
            
            # Permitir Enter para confirmar
            nome_entry.bind('<Return>', lambda e: cpf_entry.focus())
            cpf_entry.bind('<Return>', lambda e: confirmar())
            
            # Aguardar fechamento da janela
            input_window.wait_window()
            
            # Verificar se foi confirmado
            if not resultado['confirmado']:
                cadastro_window.destroy()
                return
            
            nome = resultado['nome']
            cpf = resultado['cpf']
            
            # Treinar modelo com a nova imagem
            try:
                success, resultado = self.face_system.treinar_rosto(image, nome, cpf)
                if success:
                    status_label.config(text=f"Cadastro realizado com sucesso! Nome: {nome}, CPF: {cpf}")
                    messagebox.showinfo("Sucesso", f"Rosto cadastrado com sucesso!\nNome: {nome}\nCPF: {cpf}")
                    cadastro_window.after(2000, cadastro_window.destroy)
                elif resultado == "sem_rosto":
                    messagebox.showerror("Erro", "Não foi possível detectar um rosto na imagem. Tente novamente.")
                    cadastro_window.destroy()
                elif resultado.startswith("rosto_existente"):
                    # Extrair informações do rosto existente
                    partes = resultado.split(":")
                    if len(partes) >= 3:
                        nome_existente = partes[1]
                        cpf_existente = partes[2]
                        messagebox.showwarning(
                            "Rosto Já Cadastrado",
                            f"Este rosto já está cadastrado no sistema!\n\n"
                            f"Nome: {nome_existente}\n"
                            f"CPF: {cpf_existente}\n\n"
                            f"Não é possível cadastrar o mesmo rosto novamente."
                        )
                    else:
                        messagebox.showwarning(
                            "Rosto Já Cadastrado",
                            "Este rosto já está cadastrado no sistema!\n\n"
                            "Não é possível cadastrar o mesmo rosto novamente."
                        )
                    cadastro_window.destroy()
                else:
                    messagebox.showerror("Erro", "Ocorreu um erro ao cadastrar. Tente novamente.")
                    cadastro_window.destroy()
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao cadastrar: {str(e)}")
                cadastro_window.destroy()
        
        # Botão para capturar
        btn_capture = tk.Button(
            cadastro_window,
            text="Capturar (ou pressione 'C')",
            font=("Arial", 12, "bold"),
            bg='#3498db',
            fg='white',
            command=lambda: processar_cadastro(captured_image),
            cursor='hand2',
            pady=10,
            padx=20
        )
        btn_capture.pack(pady=10)
        
        # Botão cancelar
        btn_cancel = tk.Button(
            cadastro_window,
            text="Cancelar",
            font=("Arial", 12),
            bg='#e74c3c',
            fg='white',
            command=lambda: (cap.release(), cv2.destroyAllWindows(), cadastro_window.destroy()),
            cursor='hand2',
            pady=10,
            padx=20
        )
        btn_cancel.pack()
        
        # Iniciar captura de vídeo
        update_frame()
        
    def reconhecer_rosto(self):
        """Abre janela para reconhecer rosto"""
        reconhecimento_window = tk.Toplevel(self.root)
        reconhecimento_window.title("Reconhecer Rosto")
        reconhecimento_window.geometry("800x600")
        reconhecimento_window.configure(bg='#2c3e50')
        
        # Label de instruções
        instructions = tk.Label(
            reconhecimento_window,
            text="Posicione o rosto na câmera para reconhecimento",
            font=("Arial", 14),
            bg='#2c3e50',
            fg='white',
            pady=10
        )
        instructions.pack()
        
        # Frame para vídeo
        video_frame = tk.Frame(reconhecimento_window, bg='#34495e')
        video_frame.pack(pady=20)
        
        video_label = tk.Label(video_frame, bg='#34495e')
        video_label.pack()
        
        # Frame para informações
        info_frame = tk.Frame(reconhecimento_window, bg='#2c3e50')
        info_frame.pack(pady=20)
        
        nome_label = tk.Label(
            info_frame,
            text="Nome: -",
            font=("Arial", 16, "bold"),
            bg='#2c3e50',
            fg='#3498db'
        )
        nome_label.pack()
        
        cpf_label = tk.Label(
            info_frame,
            text="CPF: -",
            font=("Arial", 16, "bold"),
            bg='#2c3e50',
            fg='#3498db'
        )
        cpf_label.pack()
        
        status_label = tk.Label(
            reconhecimento_window,
            text="Reconhecendo...",
            font=("Arial", 12),
            bg='#2c3e50',
            fg='#ecf0f1'
        )
        status_label.pack(pady=10)
        
        cap = cv2.VideoCapture(0)
        self.camera_active = True
        
        # Variáveis para controle de reconhecimento
        frame_count = 0
        recognition_interval = 10  # Reconhecer a cada 10 frames (ao invés de todos)
        last_recognition_result = (None, None)
        recognition_lock = threading.Lock()
        
        def recognize_in_thread(frame):
            """Função para reconhecer em thread separada"""
            nonlocal last_recognition_result
            try:
                # Reduzir resolução para reconhecimento mais rápido (1/4 do tamanho = 4x mais rápido)
                height, width = frame.shape[:2]
                small_frame = cv2.resize(frame, (width // 4, height // 4))
                nome, cpf = self.face_system.reconhecer(small_frame)
                
                with recognition_lock:
                    last_recognition_result = (nome, cpf)
            except Exception as e:
                print(f"Erro no reconhecimento: {e}")
                with recognition_lock:
                    last_recognition_result = (None, None)
        
        def update_recognition():
            if not self.camera_active:
                return
                
            ret, frame = cap.read()
            if ret:
                frame_copy = frame.copy()
                
                # Atualizar exibição do vídeo a cada frame (mais fluido)
                frame_count = getattr(update_recognition, 'count', 0) + 1
                update_recognition.count = frame_count
                
                # Reconhecer apenas a cada N frames para não travar
                if frame_count % recognition_interval == 0:
                    # Processar reconhecimento em thread separada
                    recognition_thread = threading.Thread(
                        target=recognize_in_thread, 
                        args=(frame,),
                        daemon=True
                    )
                    recognition_thread.start()
                
                # Usar último resultado de reconhecimento
                with recognition_lock:
                    nome, cpf = last_recognition_result
                
                # Verificar se está processando reconhecimento
                is_recognizing = (frame_count % recognition_interval == 0)
                
                if nome and cpf:
                    nome_label.config(text=f"Nome: {nome}", fg='#27ae60')
                    cpf_label.config(text=f"CPF: {cpf}", fg='#27ae60')
                    status_label.config(text="Pessoa reconhecida!", fg='#27ae60')
                    
                    # Desenhar retângulo no rosto (mais leve) - apenas se reconhecido
                    try:
                        # Usar versão menor para detecção de localização (para não travar)
                        height, width = frame.shape[:2]
                        small_frame = cv2.resize(frame, (width // 4, height // 4))
                        face_locations = self.face_system.get_face_locations(small_frame)
                        # Escalar de volta para o tamanho original
                        for (top, right, bottom, left) in face_locations:
                            top *= 4
                            right *= 4
                            bottom *= 4
                            left *= 4
                            cv2.rectangle(frame_copy, (left, top), (right, bottom), (0, 255, 0), 2)
                            cv2.putText(frame_copy, nome, (left, top - 10), 
                                      cv2.FONT_HERSHEY_DUPLEX, 0.6, (0, 255, 0), 2)
                    except Exception as e:
                        pass  # Ignorar erros de desenho para não travar
                else:
                    nome_label.config(text="Nome: -", fg='#3498db')
                    cpf_label.config(text="CPF: -", fg='#3498db')
                    # Mostrar "Reconhecendo..." apenas brevemente durante o processamento
                    # Depois mostrar "Não encontrado"
                    if is_recognizing:
                        status_label.config(text="Reconhecendo...", fg='#ecf0f1')
                    else:
                        # Sempre mostrar "Não encontrado" quando não há reconhecimento
                        status_label.config(text="Não encontrado", fg='#e74c3c')
                
                # Converter para exibição (mais rápido)
                rgb_frame = cv2.cvtColor(frame_copy, cv2.COLOR_BGR2RGB)
                display_frame = cv2.resize(rgb_frame, (640, 480))
                img = Image.fromarray(display_frame)
                imgtk = ImageTk.PhotoImage(image=img)
                video_label.imgtk = imgtk
                video_label.configure(image=imgtk)
                
                # Atualizar mais rápido para vídeo fluido (50ms = 20fps)
                video_label.after(50, update_recognition)
            else:
                status_label.config(text="Erro ao acessar câmera")
        
        # Inicializar contador
        update_recognition.count = 0
        
        def close_window():
            self.camera_active = False
            cap.release()
            cv2.destroyAllWindows()
            reconhecimento_window.destroy()
        
        reconhecimento_window.protocol("WM_DELETE_WINDOW", close_window)
        
        # Botão fechar
        btn_close = tk.Button(
            reconhecimento_window,
            text="Fechar",
            font=("Arial", 12, "bold"),
            bg='#e74c3c',
            fg='white',
            command=close_window,
            cursor='hand2',
            pady=10,
            padx=20
        )
        btn_close.pack(pady=10)
        
        # Iniciar reconhecimento
        update_recognition()
    
    def limpar_registros(self):
        """Limpa todos os registros cadastrados"""
        # Confirmar antes de limpar
        resposta = messagebox.askyesno(
            "Confirmar Limpeza",
            "Tem certeza que deseja limpar TODOS os registros cadastrados?\n\n"
            "Esta ação não pode ser desfeita!",
            icon='warning'
        )
        
        if resposta:
            sucesso = self.face_system.limpar_registros()
            if sucesso:
                messagebox.showinfo(
                    "Sucesso",
                    "Todos os registros foram limpos com sucesso!"
                )
                self.status_label.config(
                    text="Registros limpos com sucesso",
                    fg='#27ae60'
                )
            else:
                messagebox.showerror(
                    "Erro",
                    "Ocorreu um erro ao limpar os registros."
                )

def main():
    root = tk.Tk()
    app = FaceRecognitionApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()

