# Deepfake Detector

Upload a video or an image and get a verdict, a confidence score and a per-frame curve.

## Requirements
Docker Desktop, Git, and the model file `final.pt`.

## Start
1. Clone the repository and open its folder.
2. Download `final.pt` from https://drive.google.com/file/d/1FVSdBxlXmVjQHDAA7C30BIky8K0Ze-En/view?usp=drive_link and place it at `inference/model/final.pt`.
3. Copy `.env.example` to `.env` and set `JWT_SECRET` to a long random value.
4. Run `docker compose up --build`.
5. Open http://localhost:3000, click Register and create an account.

## Addresses
- App: http://localhost:3000
- API documentation: http://localhost:8000/docs
- Inference service: http://localhost:8001/health

## Tests
With the database running, create the test database once:

    docker compose exec db createdb -U app deepfake_test

Then, from `api`, in a Python 3.11 environment:

    pip install -r requirements.txt
    python -m pytest -q

## Stop
`docker compose down`. Adding `-v` also deletes all accounts and results.