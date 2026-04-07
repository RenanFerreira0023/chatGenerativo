# ✦ DeepSeek-R1 API - Documentação

Esta API foi desenvolvida para servir como uma interface de "back-end" para o modelo de linguagem **DeepSeek-R1-Distill-Llama-8B**, permitindo que outros sistemas ou ferramentas (como o Postman) interajam com a inteligência artificial sem a necessidade de uma interface gráfica.

---

## 🛠️ Tecnologias Utilizadas
1. **FastAPI**: Framework web moderno e de alto desempenho para Python. Ele gerencia as rotas e a comunicação HTTP.
2. **GPT4All**: Biblioteca que permite rodar modelos de linguagem pesados localmente, utilizando CPU ou GPU.
3. **Pydantic**: Utilizado para validar os dados que entram e saem da API (garantindo que o JSON esteja correto).
4. **Uvicorn**: O servidor que "roda" o código FastAPI.

---

## 🚀 Como Rodar a API
1. Ative seu ambiente virtual (se estiver usando um).
2. Execute o comando no terminal:
   ```bash
   python api.py
   ```
   *O servidor iniciará em `http://localhost:8000`.*

---

## 🛣️ Rotas Disponíveis

### 1. `POST /chat`
É a rota principal de conversação. 
*   **Ação**: Recebe uma pergunta, processa no modelo local e retorna a resposta gerada.
*   **Corpo da Requisição (JSON)**:
    ```json
    {
      "prompt": "Sua pergunta aqui"
    }
    ```
*   **Lógica Interna (Configuração Atual)**:
    *   **Max Tokens**: 2048 (permite respostas bem longas).
    *   **Temperatura**: 0.5 (equilíbrio entre precisão e fluidez).
*   **Retorno**: `{"response": "Texto gerado pela IA..."}`

### 2. `GET /health`
Uma rota simples de monitoramento.
*   **Ação**: Verifica se a API está online e se o modelo foi carregado com sucesso.
*   **Retorno**: `{"status": "ok", "model": "DeepSeek-R1-Distill-Llama-8B-Q4_0.gguf"}`

### 3. `GET /docs`
O FastAPI gera automaticamente uma documentação interativa.
*   **Ação**: Acesse pelo navegador para ver todos os detalhes técnicos e testar as rotas visualmente.

---

## 💻 Uso de CPU e GPU
A API foi configurada para ser flexível em relação ao hardware utilizado para rodar os modelos. Todo o controle de hardware é feito modificando variáveis no arquivo principal `config.py`:

*   **GPU (Placa de Vídeo)**: Com a configuração `USE_GPU = True`, o sistema carregará o processamento diretamente na placa de vídeo. Isso garante uma performance e geração de tokens significativamente mais rápida.
    *   **⚠️ Requisitos para Aceleração via GPU (NVIDIA)**:
        *   **Drivers**: Certifique-se de que o driver da sua placa de vídeo NVIDIA está atualizado.
        *   **CUDA Toolkit**: É estritamente necessário instalar o [NVIDIA CUDA Toolkit](https://developer.nvidia.com/cuda-downloads) (preferencialmente versão 11.8 ou 12.x) no seu Windows. Se o driver CUDA não estiver acessível nas variáveis de ambiente (`PATH`), as bibliotecas gerarão erro ao tentar acelerar o modelo.
        *   **Troubleshooting de Erros**: Se você enxergar um erro no terminal dizendo `LoadLibraryExW failed with error 0x7e`, significa que faltam as bibliotecas do CUDA na sua máquina. Se observar erros parecidos com `ErrorOutOfDeviceMemory`, significa que sua placa não tem VRAM suficiente (são recomendados pelo menos 6~8GB para Llama 8B completo). Em ambos os casos, a biblioteca fará um *fallback* e rodará o modelo na sua CPU de qualquer jeito, garantindo que não pare de funcionar.
*   **CPU (Processador)**: Com a configuração `USE_GPU = False`, o sistema rodará usando exclusivamente o processador e a memória RAM principal. É um processamento que será naturalmente mais lento, mas serve como a via mais segura em ambientes onde as bibliotecas de sistema da GPU (CUDA) não estão configuradas ou instaladas.

---

## 🧠 Ciclo de Vida do Modelo
Diferente do Streamlit (que pode recarregar a cada clique), a API carrega o modelo **uma única vez** assim que o servidor inicia. Isso economiza memória e torna as respostas subsequentes muito mais rápidas, pois o modelo já está "aquecido" na memória RAM (ou VRAM, caso esteja na GPU).

---

## 📝 Notas de Implementação
*   O modelo define dinamicamente onde rodar via variável `DEVICE` com base no boolean `USE_GPU`.
*   O sistema utiliza `chat_session()` do GPT4All para manter a coerência durante a geração da resposta.
*   Erros inesperados durante a geração são capturados e retornados como `Status 500` com a descrição do erro para facilitar o debug.
