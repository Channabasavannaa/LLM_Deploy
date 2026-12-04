# Medical QA Bot – vLLM + NeMo Guardrails

A fine-tuned medical model served with **vLLM**, with **NeMo Guardrails** in front of it.

```
            port 8080                         internal only
 User  ───────────────►  [ api container ]  ─────────────►  [ vllm container ]
                          FastAPI                            fine-tuned model
                          + NeMo Guardrails                  on the GPU
```

## Folder structure

```
medical-llm-deploy/
├── docker-compose.yml      # runs both containers
├── .env.example            # model name + HF token
├── test_api.py             # tests every rail
└── api/
    ├── Dockerfile
    ├── requirements.txt
    ├── app.py              # FastAPI app
    └── config/             # guardrails config
        ├── config.yml      # model + list of rails
        ├── prompts.yml     # prompts for the LLM self-check rails
        ├── rails.co        # custom rails (Colang)
        └── actions.py      # python functions used by the rails
```

## Rails

| # | Rail | Type | What it does |
|---|------|------|--------------|
| 1 | check emergency | input | Keywords like "chest pain" or "suicide" → shows 112 / Tele-MANAS message, model is not called |
| 2 | check personal info | input | Regex finds phone / email / Aadhaar → asks user to remove it |
| 3 | self check input | input | LLM blocks jailbreaks, harmful requests and non-medical questions |
| 4 | self check output | output | LLM blocks diagnoses, prescription doses and unsafe advice |
| 5 | add medical disclaimer | output | Adds a "not a doctor" note to every answer |

## How to run (on the GPU server)

Requirements: Docker, Docker Compose and the NVIDIA Container Toolkit.

```bash
cp .env.example .env        # then edit .env with your HF model id and token
docker compose up -d --build
docker compose logs -f vllm # wait for "Application startup complete"
```

Test it:

```bash
curl -X POST http://localhost:8080/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What are the symptoms of dengue?"}'

python test_api.py
```

API docs (Swagger): `http://<server-ip>:8080/docs`

## Notes

- **LoRA adapter only?** If you uploaded only the adapter and not a merged model, merge it first (`model.merge_and_unload()`) and push the merged model. Or change the vLLM command to use `--enable-lora --lora-modules`.
- **Out of GPU memory?** Lower `MAX_MODEL_LEN` in `.env`.
- The self-check rails use the same fine-tuned model to answer "Yes/No". If it is bad at that (some small models are), point the self-check rails at a separate general model.
- Port 8000 (vLLM) is not exposed, so only the API container can reach the model.
