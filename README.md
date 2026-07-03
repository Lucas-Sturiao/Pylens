# Pylens 🔍

O Pylens é uma ferramenta de automação com interface gráfica desenvolvida em Python para transformar arquivos PDF comuns em PDFs pesquisáveis, utilizando a tecnologia OCR (Reconhecimento Óptico de Caracteres).

## 🚀 Pré-requisitos

Para que o Pylens funcione corretamente em qualquer máquina, é necessário ter instalado:

1. **Python 3.x**
2. **Tesseract OCR:** O motor de OCR que o `ocrmypdf` utiliza para processar as imagens.
3. **Ghostscript:** Necessário para o processamento e manipulação de arquivos PDF.

---

## 📥 Instalação dos Pré-requisitos

### 1. Tesseract OCR
O Tesseract é essencial para a leitura de texto nas imagens dos PDFs.
* **Windows:** Baixe o instalador oficial no [GitHub do Tesseract (UB-Mannheim)](https://github.com/UB-Mannheim/tesseract/wiki). 
    * *Dica:* Durante a instalação, marque a opção de instalar pacotes de idiomas adicionais.
    * *Importante:* Adicione o caminho da pasta de instalação (ex: `C:\Program Files\Tesseract-OCR`) às Variáveis de Ambiente (PATH) do seu sistema.
* **Linux (Ubuntu/Debian):** `sudo apt install tesseract-ocr tesseract-ocr-por`
* **macOS:** `brew install tesseract`

### 2. Ghostscript
O Ghostscript é utilizado pelo `ocrmypdf` para processar e otimizar os PDFs.
* **Windows:** Baixe a versão mais recente em [Ghostscript Downloads](https://ghostscript.com/releases/gsdnld.html).
* **Linux:** `sudo apt install ghostscript`
* **macOS:** `brew install ghostscript`

---

## 🛠️ Como rodar o projeto

1. **Clone o repositório:**
   ```bash
   git clone [https://github.com/seu-usuario/pylens.git](https://github.com/seu-usuario/pylens.git)
   cd pylens

2. **Instale as dependências Python:**
   ```bash
   pip install customtkinter ocrmypdf tkinterdnd2-universal

3. **Execute o aplicativo:**
   ```bash
   python Pylens.py

---

## 💡 Informações Adicionais

* **Idioma:** O software está configurado para o idioma português (`por`). Se precisar processar documentos em outros idiomas, certifique-se de que os pacotes de dados correspondentes do Tesseract estejam instalados no seu sistema.
* **Portabilidade:** Este código foi desenvolvido utilizando caminhos relativos e bibliotecas padrão, garantindo que ele funcione em qualquer ambiente Windows, Linux ou macOS, desde que as dependências acima estejam configuradas.

---

## 📬 Suporte e Contato

Caso encontre dificuldades durante a instalação ou identifique algum comportamento inesperado, sinta-se à vontade para entrar em contato ou abrir uma *issue* no repositório.

**E-mail para suporte:** [lucasltstb@gmail.com](mailto:lucasltstb@gmail.com)