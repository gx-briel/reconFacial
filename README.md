# Sistema de Reconhecimento Facial com IA

Sistema de reconhecimento facial desenvolvido em Python utilizando aprendizado de máquina para identificar pessoas através de suas características faciais.

## Funcionalidades

- **Cadastro de Rostos**: Capture e treine o modelo com novos rostos, associando nome e CPF
- **Reconhecimento em Tempo Real**: Identifique pessoas através da câmera em tempo real

## Requisitos

- Python 3.8 ou superior
- Webcam/Câmera conectada ao computador
- Windows, Linux ou macOS

## Instalação

1. Clone ou baixe este repositório

2. Instale as dependências:

```bash
pip install -r requirements.txt
```

**Nota**: A instalação do `dlib` pode ser um pouco mais complexa dependendo do seu sistema operacional:

### Windows:
```bash
pip install dlib
```

Se houver problemas, você pode precisar instalar o Visual Studio Build Tools ou usar uma versão pré-compilada.

### Linux:
```bash
sudo apt-get update
sudo apt-get install build-essential cmake
sudo apt-get install libopenblas-dev liblapack-dev
pip install dlib
```

### macOS:
```bash
brew install cmake
pip install dlib
```

## Como Usar

1. Execute o programa principal:

```bash
python main.py
```

2. **Cadastrar um novo rosto**:
   - Clique no botão "Cadastrar"
   - Posicione o rosto na frente da câmera
   - Pressione o botão "Capturar" ou a tecla 'C'
   - Digite o nome e CPF da pessoa
   - O sistema irá treinar o modelo com essa nova face

3. **Reconhecer uma pessoa**:
   - Clique no botão "Reconhecer"
   - Posicione o rosto na frente da câmera
   - O sistema identificará automaticamente a pessoa e exibirá nome e CPF

## Estrutura do Projeto

- `main.py`: Interface gráfica principal (tkinter)
- `face_recognition_system.py`: Módulo de reconhecimento facial usando a biblioteca face_recognition
- `requirements.txt`: Lista de dependências do projeto
- `face_data.json`: Arquivo JSON com dados cadastrados (backup)
- `face_encodings.pkl`: Arquivo pickle com encodings das faces (dados principais)

## Tecnologias Utilizadas

- **Python**: Linguagem de programação
- **OpenCV**: Processamento de imagens e captura de vídeo
- **face_recognition**: Biblioteca de reconhecimento facial baseada em dlib
- **tkinter**: Interface gráfica
- **NumPy**: Computação numérica
- **Pillow**: Processamento de imagens

## Observações

- O sistema funciona melhor com boa iluminação
- Tente manter o rosto centralizado na câmera
- O reconhecimento melhora com múltiplas capturas da mesma pessoa
- Os dados são salvos localmente nos arquivos `face_data.json` e `face_encodings.pkl`

## Solução de Problemas

### Erro ao instalar dlib
- No Windows, tente instalar Visual Studio Build Tools
- No Linux, certifique-se de ter todas as dependências de compilação instaladas
- Considere usar uma distribuição conda que já inclui dlib pré-compilado

### Câmera não funciona
- Verifique se a câmera não está sendo usada por outro programa
- Teste a câmera com outro aplicativo
- No Linux, pode ser necessário ajustar permissões

### Reconhecimento não funciona bem
- Certifique-se de ter boa iluminação
- Tente cadastrar a mesma pessoa múltiplas vezes
- Ajuste o parâmetro `tolerance` no arquivo `face_recognition_system.py` (linha ~132)

## Licença

Este projeto é de uso educacional.

