import tkinter as tk
from tkinter import ttk
import random
import re
import json 
import os   

# ==========================================
# 1. CEREBRO DEL AGENTE: Q-Learning (EK Pizza)
# ==========================================
class QLearningChatbot:
    def __init__(self, alpha=0.5, epsilon=0.3):
        self.alpha = alpha      
        self.epsilon = epsilon  
        self.archivo_memoria = "cerebro_ekpizza.json" 
        
        self.states = {
            "S0": {"name": "S0: Saludo", "keywords": ["hola", "buenas", "que tal", "saludos", "buenos"]},
            "S1": {"name": "S1: Menú", "keywords": ["menu", "menú", "pizza", "pizzas", "sabores", "ofrecen", "venden"]},
            "S2": {"name": "S2: Precios", "keywords": ["cuanto", "precio", "precios", "cuesta", "valor", "dólares", "dolares"]},
            "S3": {"name": "S3: Extras", "keywords": ["extra", "extras", "adicionales", "adicional", "bebidas", "refresco", "borde", "queso"]},
            "S4": {"name": "S4: Despedida", "keywords": ["adios", "adiós", "chao", "hasta luego", "nos vemos", "gracias"]},
            "S5": {"name": "S5: Desconocido", "keywords": []} 
        }
        
        self.actions = {
            "A0": "🍕 ¡Hola! Bienvenido a EK Pizza Delivery. ¿En qué te puedo ayudar?",
            "A1": "🍕 Tenemos pizzas: Margarita, Pepperoni, Hawaiana y la Especial EK.",
            "A2": "💵 Los precios son: Personal $5, Mediana $10, Familiar $15.",
            "A3": "🥤 Extras: Borde de queso ($2), Extra Pepperoni ($1.5) y Refresco de 1.5L ($3).",
            "A4": "🛵 ¡Gracias por elegirnos! Tu pedido llegará calientito pronto.",
            "A5": "😅 Disculpa, solo soy un experto en pizzas. Pregúntame sobre nuestro menú, precios o extras."
        }
        
        if os.path.exists(self.archivo_memoria):
            with open(self.archivo_memoria, "r", encoding="utf-8") as f:
                self.q_table = json.load(f)
        else:
            self.q_table = {s: {a: 0.0 for a in self.actions} for s in self.states}
            
    def guardar_memoria(self):
        with open(self.archivo_memoria, "w", encoding="utf-8") as f:
            json.dump(self.q_table, f, indent=4)
        
    def get_intent(self, user_input):
        user_input = user_input.lower()
        for state_key, state_data in self.states.items():
            if state_key == "S5": continue
            for kw in state_data["keywords"]:
                if re.search(r'\b' + kw + r'\b', user_input):
                    return state_key
        return "S5"
        
    def choose_action(self, state):
        if random.uniform(0, 1) < self.epsilon:
            action = random.choice(list(self.actions.keys())) 
        else:
            max_q = max(self.q_table[state].values())
            best_actions = [a for a, q in self.q_table[state].items() if q == max_q]
            action = random.choice(best_actions) 
        return action
        
    def update_q_value(self, state, action, reward):
        q_ant = self.q_table[state][action]
        q_nuevo = q_ant + self.alpha * (reward - q_ant)
        self.q_table[state][action] = q_nuevo
        self.guardar_memoria() 
        return q_ant, q_nuevo

# ==========================================
# 2. INTERFAZ GRÁFICA (Estilo Pizzería)
# ==========================================
class ChatbotApp:
    def __init__(self, root):
        self.root = root
        self.root.title("EK Pizza Delivery - Asesor Virtual 🍕")
        self.root.geometry("900x530") 
        self.root.configure(bg="#fff3e0") 
        
        self.bot = QLearningChatbot()
        self.setup_ui()
        
    def setup_ui(self):
        # Panel Izquierdo (Chat)
        self.left_frame = tk.Frame(self.root, bg="#fff3e0", width=420)
        self.left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)
        self.left_frame.pack_propagate(False)
        
        tk.Label(self.left_frame, text="🍕 EK Pizza Delivery Chat", font=("Arial", 14, "bold"), bg="#d32f2f", fg="white", pady=8).pack(fill=tk.X)
        
        self.chat_canvas = tk.Canvas(self.left_frame, bg="#ffffff", highlightthickness=1, highlightbackground="#d32f2f")
        self.chat_scrollbar = ttk.Scrollbar(self.left_frame, orient="vertical", command=self.chat_canvas.yview)
        self.chat_inner_frame = tk.Frame(self.chat_canvas, bg="#ffffff")
        
        self.chat_inner_frame.bind("<Configure>", lambda e: self.chat_canvas.configure(scrollregion=self.chat_canvas.bbox("all")))
        self.chat_canvas.create_window((0, 0), window=self.chat_inner_frame, anchor="nw", width=390)
        self.chat_canvas.configure(yscrollcommand=self.chat_scrollbar.set)
        
        self.chat_canvas.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        self.chat_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.input_frame = tk.Frame(self.left_frame, bg="#fff3e0", pady=10)
        self.input_frame.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.entry_msg = tk.Entry(self.input_frame, font=("Arial", 11), relief=tk.SOLID, bd=1)
        self.entry_msg.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0,5), ipady=6)
        self.entry_msg.bind("<Return>", lambda event: self.send_message())
        
        self.btn_send = tk.Button(self.input_frame, text="Enviar 🚀", bg="#f57c00", fg="white", font=("Arial", 10, "bold"), command=self.send_message, relief=tk.FLAT)
        self.btn_send.pack(side=tk.RIGHT, ipadx=10, ipady=2)

        # Panel Derecho (Tabla Q y Controles)
        self.right_frame = tk.Frame(self.root, bg="#ffffff", bd=1, relief=tk.SOLID)
        self.right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(self.right_frame, text="🧠 Aprendizaje del Bot (Q-Table)", font=("Arial", 12, "bold"), bg="#ffffff", fg="#d32f2f").pack(pady=(10, 5))
        
        self.modo_entrenamiento = tk.BooleanVar(value=True)
        self.chk_entrenamiento = tk.Checkbutton(self.right_frame, text="Modo Entrenamiento (Permitir que adivine/aprenda)", variable=self.modo_entrenamiento, command=self.cambiar_modo, bg="#ffffff", font=("Arial", 9, "bold"), fg="#1565c0")
        self.chk_entrenamiento.pack(pady=5)

        leyenda = "S0:Saludo | S1:Menú | S2:Precios | S3:Extras | S4:Despedida | S5:Fuera de Tema"
        tk.Label(self.right_frame, text=leyenda, font=("Arial", 9), bg="#ffffff", fg="#555").pack(pady=(0,10))
        
        columns = ("Est", "A0", "A1", "A2", "A3", "A4", "A5")
        self.tree = ttk.Treeview(self.right_frame, columns=columns, show="headings", height=7)
        
        self.tree.column("Est", width=40, anchor=tk.CENTER)
        for col in columns[1:]:
            self.tree.column(col, width=45, anchor=tk.CENTER)
            self.tree.heading(col, text=col)
        self.tree.heading("Est", text="Est")
        
        self.tree.pack(fill=tk.X, padx=10)
        
        self.update_q_table_ui()
        
        self.lbl_math = tk.Label(self.right_frame, text="Memoria lista.\nEsperando mensajes...", font=("Courier", 10), bg="#212121", fg="#4CAF50", wraplength=400, justify=tk.LEFT)
        self.lbl_math.pack(fill=tk.BOTH, expand=True, pady=10, padx=10)

    def cambiar_modo(self):
        if self.modo_entrenamiento.get():
            self.bot.epsilon = 0.3 
            self.lbl_math.config(text="MODO ENTRENAMIENTO ACTIVO.\nEl bot probará respuestas al azar a veces.")
        else:
            self.bot.epsilon = 0.0 
            self.lbl_math.config(text="MODO EXPERTO ACTIVO.\nEl bot dará SIEMPRE la respuesta con puntaje más alto.")

    def send_message(self):
        user_text = self.entry_msg.get().strip()
        if not user_text: return
        self.entry_msg.delete(0, tk.END)
        self.add_message_bubble(user_text, is_user=True)
        
        state = self.bot.get_intent(user_text)
        action = self.bot.choose_action(state)
        bot_response = self.bot.actions[action]
        
        self.root.after(400, lambda: self.add_message_bubble(bot_response, is_user=False, state=state, action=action))
        
    def add_message_bubble(self, text, is_user, state=None, action=None):
        frame = tk.Frame(self.chat_inner_frame, bg="#ffffff")
        frame.pack(fill=tk.X, pady=5, padx=5)
        
        if is_user:
            tk.Label(frame, text=text, bg="#ffe0b2", fg="black", padx=10, pady=5, font=("Arial", 10), wraplength=220, justify=tk.LEFT, relief=tk.SOLID, bd=1).pack(side=tk.RIGHT)
        else:
            bubble = tk.Frame(frame, bg="#f5f5f5", padx=5, pady=5, relief=tk.SOLID, bd=1)
            bubble.pack(side=tk.LEFT)
            tk.Label(bubble, text=f"[{action}] {text}", bg="#f5f5f5", font=("Arial", 10), wraplength=240, justify=tk.LEFT).pack(anchor="w")
            
            if state is not None and action is not None and self.modo_entrenamiento.get():
                eval_frame = tk.Frame(bubble, bg="#f5f5f5")
                eval_frame.pack(anchor="w", pady=5)
                tk.Button(eval_frame, text="👍 Correcto", bg="#4CAF50", fg="white", font=("Arial", 8, "bold"), command=lambda: self.evaluate(state, action, 1, eval_frame, bubble), relief=tk.FLAT).pack(side=tk.LEFT, padx=2)
                tk.Button(eval_frame, text="👎 Error", bg="#f44336", fg="white", font=("Arial", 8, "bold"), command=lambda: self.evaluate(state, action, -1, eval_frame, bubble), relief=tk.FLAT).pack(side=tk.LEFT, padx=2)

        # ===============================================
        # NUEVO: AUTO-SCROLL (Bajar la ventana de chat)
        # ===============================================
        self.chat_canvas.update_idletasks() # Fuerza a la pantalla a calcular el tamaño del nuevo mensaje
        self.chat_canvas.yview_moveto(1.0)  # Desliza la barra al 100% hacia abajo
        # ===============================================

    def evaluate(self, state, action, reward, eval_frame, bubble):
        q_ant, q_nuevo = self.bot.update_q_value(state, action, reward)
        self.update_q_table_ui()
        self.lbl_math.config(text=f"Aprendiendo Q({state}, {action}):\nAnterior: {q_ant:.2f} \nNuevo: {q_nuevo:.2f}\n[Memoria Guardada en Archivo 💾]")
        eval_frame.destroy()
        tk.Label(bubble, text="Evaluado ✔️" if reward>0 else "Corregido ❌", fg="green" if reward>0 else "red", bg="#f5f5f5", font=("Arial", 8, "bold")).pack(anchor="w")
        
        # Hacemos auto-scroll aquí también para que al quitar los botones no se suba la pantalla sola
        self.chat_canvas.update_idletasks()
        self.chat_canvas.yview_moveto(1.0)

    def update_q_table_ui(self):
        for item in self.tree.get_children(): self.tree.delete(item)
        for s in self.bot.states.keys():
            row = [s] + [f"{self.bot.q_table[s][a]:.2f}" for a in self.bot.actions.keys()]
            self.tree.insert("", tk.END, values=row)

if __name__ == "__main__":
    root = tk.Tk()
    app = ChatbotApp(root)
    root.mainloop()