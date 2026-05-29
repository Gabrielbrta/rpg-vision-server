# 🎥 rpg-vision-server

Servidor Python com visão computacional para sincronizar um tabuleiro físico com My Quest Book.

Resumo rápido:
- FastAPI + WebSocket (uvicorn)
- OpenCV para detecção de grid e mudança de células
- WebSocket padrão em ws://localhost:8765/ws

Instalação (local):
```bash
git clone https://github.com/Gabrielbrta/rpg-vision-server.git
cd rpg-vision-server
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

Calibração recomendada (no My Quest Book):
1. Aponte câmera (45-60°)
2. Clique "Calibrar Manualmente"
3. Clique nos 4 cantos do tabuleiro (Sup. Esq → Sup. Dir → Inf. Esq → Inf. Dir)
4. Clique "Setar Grid"
5. Com o tabuleiro vazio, clique "Pegar referência vazia"
6. Clique "Confirmar"

Observações: o servidor abre a porta local 8765 para WebSocket; se usar Netlify para frontend, rode o servidor na mesma máquina/rede do navegador ou exponha o servidor em IP acessível.

Arquivos importantes:
- `app/main.py` - FastAPI app e WebSocket
- `app/calibration/calibrator.py` - código de detecção de grid e mudança de células
- `run.py` - entrypoint (uvicorn)

License: GPL-3.0
