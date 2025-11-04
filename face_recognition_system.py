import face_recognition
import cv2
import numpy as np
import json
import os
import pickle
from pathlib import Path

class FaceRecognitionSystem:
    def __init__(self):
        self.known_encodings = []
        self.known_names = []
        self.known_cpfs = []
        self.data_file = "face_data.json"
        self.encodings_file = "face_encodings.pkl"
        
        # Carregar dados existentes
        self.carregar_dados()
    
    def carregar_dados(self):
        """Carrega dados de faces conhecidas do arquivo"""
        # Carregar encodings
        if os.path.exists(self.encodings_file):
            try:
                with open(self.encodings_file, 'rb') as f:
                    data = pickle.load(f)
                    self.known_encodings = data.get('encodings', [])
                    self.known_names = data.get('names', [])
                    self.known_cpfs = data.get('cpfs', [])
                print(f"Dados carregados: {len(self.known_names)} pessoas cadastradas")
            except Exception as e:
                print(f"Erro ao carregar encodings: {e}")
                self.known_encodings = []
                self.known_names = []
                self.known_cpfs = []
        
        # Carregar dados JSON (backup)
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # Se não temos encodings, tentar reconstruir
                    if len(self.known_encodings) == 0 and len(data) > 0:
                        print("Tentando reconstruir encodings a partir de imagens salvas...")
                        # Aqui poderíamos reconstruir, mas por simplicidade vamos apenas carregar
                        # os dados JSON para referência
                    print(f"Dados JSON carregados: {len(data)} registros")
            except Exception as e:
                print(f"Erro ao carregar JSON: {e}")
    
    def salvar_dados(self):
        """Salva dados de faces conhecidas no arquivo"""
        # Salvar encodings em formato pickle (mais eficiente)
        try:
            data = {
                'encodings': self.known_encodings,
                'names': self.known_names,
                'cpfs': self.known_cpfs
            }
            with open(self.encodings_file, 'wb') as f:
                pickle.dump(data, f)
            print("Encodings salvos com sucesso")
        except Exception as e:
            print(f"Erro ao salvar encodings: {e}")
        
        # Salvar dados JSON como backup
        try:
            json_data = []
            for i in range(len(self.known_names)):
                json_data.append({
                    'nome': self.known_names[i],
                    'cpf': self.known_cpfs[i]
                })
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(json_data, f, ensure_ascii=False, indent=2)
            print("Dados JSON salvos com sucesso")
        except Exception as e:
            print(f"Erro ao salvar JSON: {e}")
    
    def verificar_rosto_existente(self, face_encoding):
        """
        Verifica se um rosto já está cadastrado baseado no encoding facial
        
        Args:
            face_encoding: Encoding facial a ser verificado
            
        Returns:
            tuple: (bool, str, str) - (existe, nome, cpf) ou (False, None, None)
        """
        if len(self.known_encodings) == 0:
            return False, None, None
        
        try:
            # Comparar com todos os rostos cadastrados
            matches = face_recognition.compare_faces(
                self.known_encodings,
                face_encoding,
                tolerance=0.5  # Tolerância mais rigorosa para detectar duplicatas
            )
            
            face_distances = face_recognition.face_distance(
                self.known_encodings,
                face_encoding
            )
            
            # Verificar se há match
            for i, match in enumerate(matches):
                if match and face_distances[i] < 0.5:
                    return True, self.known_names[i], self.known_cpfs[i]
            
            return False, None, None
            
        except Exception as e:
            print(f"Erro ao verificar rosto existente: {e}")
            return False, None, None
    
    def treinar_rosto(self, image, nome, cpf):
        """
        Treina o modelo com uma nova imagem de rosto
        
        Args:
            image: Imagem BGR do OpenCV
            nome: Nome da pessoa
            cpf: CPF da pessoa
            
        Returns:
            tuple: (bool, str) - (sucesso, mensagem) 
                   mensagem pode ser "sucesso", "rosto_existente", "sem_rosto", "erro"
        """
        try:
            # Converter BGR para RGB (face_recognition usa RGB)
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Encontrar localizações dos rostos
            face_locations = face_recognition.face_locations(rgb_image)
            
            if len(face_locations) == 0:
                print("Nenhum rosto detectado na imagem")
                return False, "sem_rosto"
            
            if len(face_locations) > 1:
                print(f"Mais de um rosto detectado ({len(face_locations)}). Usando o primeiro.")
            
            # Obter encoding do primeiro rosto
            face_encoding = face_recognition.face_encodings(rgb_image, face_locations)[0]
            
            # Verificar se o rosto já está cadastrado
            existe, nome_existente, cpf_existente = self.verificar_rosto_existente(face_encoding)
            
            if existe:
                print(f"Rosto já cadastrado: {nome_existente} (CPF: {cpf_existente})")
                return False, f"rosto_existente:{nome_existente}:{cpf_existente}"
            
            # Verificar se já existe pessoa com mesmo nome (atualizar)
            if nome in self.known_names:
                # Atualizar dados existentes
                index = self.known_names.index(nome)
                self.known_encodings[index] = face_encoding
                self.known_cpfs[index] = cpf
                print(f"Atualizado cadastro de {nome}")
            else:
                # Adicionar novo cadastro
                self.known_encodings.append(face_encoding)
                self.known_names.append(nome)
                self.known_cpfs.append(cpf)
                print(f"Novo cadastro adicionado: {nome}")
            
            # Salvar dados
            self.salvar_dados()
            
            return True, "sucesso"
            
        except Exception as e:
            print(f"Erro ao treinar rosto: {e}")
            return False, "erro"
    
    def reconhecer(self, image):
        """
        Reconhece uma pessoa na imagem
        
        Args:
            image: Imagem BGR do OpenCV (pode já estar redimensionada)
            
        Returns:
            tuple: (nome, cpf) da pessoa reconhecida, ou (None, None) se não reconhecida
        """
        if len(self.known_encodings) == 0:
            return None, None
        
        try:
            # Converter BGR para RGB (se ainda não estiver)
            if len(image.shape) == 3 and image.shape[2] == 3:
                rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            else:
                rgb_image = image
            
            # Encontrar localizações dos rostos usando modelo mais rápido (HOG)
            # model='cnn' é mais preciso mas muito mais lento, 'hog' é mais rápido
            face_locations = face_recognition.face_locations(rgb_image, model='hog')
            
            if len(face_locations) == 0:
                return None, None
            
            # Obter encodings apenas do primeiro rosto (mais rápido)
            face_encodings = face_recognition.face_encodings(rgb_image, face_locations, num_jitters=1)
            
            if len(face_encodings) == 0:
                return None, None
            
            # Usar apenas o primeiro rosto encontrado
            face_encoding = face_encodings[0]
            
            # Calcular distâncias
            matches = face_recognition.compare_faces(
                self.known_encodings, 
                face_encoding,
                tolerance=0.6  # Ajuste este valor conforme necessário (menor = mais rigoroso)
            )
            
            face_distances = face_recognition.face_distance(
                self.known_encodings, 
                face_encoding
            )
            
            # Encontrar o melhor match
            best_match_index = np.argmin(face_distances)
            
            if matches[best_match_index] and face_distances[best_match_index] < 0.6:
                nome = self.known_names[best_match_index]
                cpf = self.known_cpfs[best_match_index]
                return nome, cpf
            
            return None, None
            
        except Exception as e:
            print(f"Erro ao reconhecer rosto: {e}")
            return None, None
    
    def get_face_locations(self, image):
        """
        Obtém as localizações dos rostos na imagem
        
        Args:
            image: Imagem BGR do OpenCV (pode já estar redimensionada)
            
        Returns:
            list: Lista de tuplas (top, right, bottom, left)
        """
        try:
            # Converter BGR para RGB (se necessário)
            if len(image.shape) == 3 and image.shape[2] == 3:
                rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            else:
                rgb_image = image
            
            # Usar modelo HOG para detecção mais rápida
            face_locations = face_recognition.face_locations(rgb_image, model='hog')
            return face_locations
        except Exception as e:
            print(f"Erro ao obter localizações: {e}")
            return []
    
    def limpar_registros(self):
        """
        Limpa todos os registros cadastrados
        
        Returns:
            bool: True se a limpeza foi bem-sucedida
        """
        try:
            # Limpar dados em memória
            self.known_encodings = []
            self.known_names = []
            self.known_cpfs = []
            
            # Remover arquivos
            if os.path.exists(self.encodings_file):
                os.remove(self.encodings_file)
            
            if os.path.exists(self.data_file):
                os.remove(self.data_file)
            
            print("Todos os registros foram limpos com sucesso")
            return True
            
        except Exception as e:
            print(f"Erro ao limpar registros: {e}")
            return False

