## Hi, I'm Harsh

ML engineer at PharynxAI (Noida, India). I build computer vision and voice AI systems that run in production: on real cameras and on fixed hardware.

**What I've shipped at work**

- **Automated driving tests:** the backend that scores driving tests at 40+ test tracks, fully on-premise. 4–6 RTSP cameras per track, 6,000–7,000 tests a day.
- **2× throughput on the same GPUs:** took the video pipeline from 8 to 16 FPS with per-camera capture threads, inference in worker processes, and YOLO and RF-DETR on separate CUDA streams.
- **A VLM second opinion:** an on-device vision-language model (llama.cpp) that re-checks what the detectors get wrong. Tests ending in an error fell from about 4 in 10 to about 1 in 25.
- **Auto-annotation:** SeC video segmentation plus detector pre-labels grew the training set from 5K to 300K+ images.
- **Voice AI for Indian languages:** LiveKit voice agents on the phone network through Plivo SIP trunks, and VoxCPM text-to-speech trained for Indic languages.

**Projects here**

| Project | What it is |
|---|---|
| [InterviewAssist](https://github.com/crockrocks/InterviewAssist) | Agentic RAG for candidate screening: LangGraph router, dense + BM25 retrieval over Qdrant, query rewriting, RAGAS evaluation |
| [Business_Use_Case](https://github.com/crockrocks/Business_Use_Case) | Multi-agent system that researches a company and writes an AI/ML use-case report |
| [BUD](https://github.com/crockrocks/BUD) | My first project: an AI companion app (Flutter + Python) for chatting with characters, plus a React web version |

Currently building **phone-agent-indic**, a Hindi phone agent on LiveKit and Plivo.

**Stack:** Python · PyTorch · OpenCV · YOLO · RF-DETR · ONNX Runtime · CUDA · llama.cpp · LangGraph · Qdrant · LiveKit · FastAPI · Docker · NATS

[Portfolio](https://harsh-pant.vercel.app) · [LinkedIn](https://www.linkedin.com/in/crockrocks)
