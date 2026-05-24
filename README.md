# Express Frontend + Flask MongoDB Atlas Backend

This project has two separate apps:

- `frontend/`: Express and Node.js form UI
- `backend/`: Flask API that stores submitted form data in MongoDB Atlas

## Folder Structure

```text
.
├── backend
│   ├── app.py
│   ├── requirements.txt
│   └── .env.example
├── frontend
│   ├── public
│   │   └── styles.css
│   ├── views
│   │   └── index.ejs
│   ├── package.json
│   ├── server.js
│   └── .env.example
└── README.md
```

## Configure Backend

```bash
cd backend
cp .env.example .env
```

Edit `backend/.env` and replace `MONGO_URI` with your MongoDB Atlas connection string.

## Run Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

The Flask API runs at `http://localhost:5000`.

## Configure Frontend

```bash
cd frontend
cp .env.example .env
npm install
npm start
```

The Express frontend runs at `http://localhost:3000`.

## Form Fields

The form sends these fields to the Flask backend:

- Item Name
- Item ID
- Item UUID
- Item Hash

The Flask backend stores them in MongoDB Atlas with a `createdAt` timestamp.

## Run With Docker

Build both images:

```bash
docker build -t item-backend ./backend
docker build -t item-frontend ./frontend
```

Create a shared Docker network:

```bash
docker network create item-network
```

Run the Flask backend:

```bash
docker run --rm \
  --name backend \
  --network item-network \
  -p 5001:5000 \
  --env-file backend/.env \
  item-backend
```

Run the Express frontend in a second terminal:

```bash
docker run --rm \
  --name frontend \
  --network item-network \
  -p 3000:3000 \
  -e BACKEND_URL=http://backend:5000 \
  item-frontend
```

Open the frontend at `http://localhost:3000`.

## Run With Docker Compose

Make sure `backend/.env` exists before starting:

```bash
cp backend/.env.example backend/.env
```

Start both services on the same Docker network:

```bash
docker compose up --build
```

Open the frontend at `http://localhost:3000`.

The backend health endpoint is available at `http://localhost:5002/api/health`.

Stop both services:

```bash
docker compose down
```
