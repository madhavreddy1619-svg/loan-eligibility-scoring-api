# Loan Eligibility Scoring API

A FastAPI application that uses a machine learning model to evaluate loan applications and return an eligibility score and decision.

The application stores applicant information and scoring results in PostgreSQL. It is containerized with Docker and deployed on AWS EC2.

## What this project does

A user sends loan application details to the API, such as income, loan amount, credit score, employment history, and existing debt.

The API then:

1. Validates the request.
2. Sends the application to the trained machine learning model.
3. Gets the probability of approval.
4. Converts that probability into an eligibility score.
5. Returns an Approved or Rejected decision.
6. Saves the applicant and scoring result in PostgreSQL.

The project also keeps the scoring result and model version so that previous application results can be retrieved later.

## Tech Stack

- Python 3.10
- FastAPI
- Pydantic
- scikit-learn
- Pandas
- NumPy
- SQLAlchemy
- PostgreSQL
- Supabase
- Docker
- AWS EC2
- Uvicorn
- pytest

## Project Structure

```
loan_eligibility-apii/
│
├── app/
│ ├── __init__.py
│ ├── main.py
│ ├── database.py
│ ├── models.py
│ └── schemas.py
│
├── ml/
│ ├── loan_data.csv
│ ├── model.pkl
│ ├── predict.py
│ └── train.py
│
├── tests/
│ └── test_api.py
│
├── .dockerignore
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Machine Learning

I used a Random Forest classifier for the loan prediction part of the project.

The model uses these features:

- Income
- Loan amount
- Credit score
- Employment years
- Existing debt
- Dependents
- Education
- Self-employed status

The categorical fields are encoded using OneHotEncoder, and the preprocessing and model are kept together in a scikit-learn pipeline.

The trained pipeline is saved as:
```
ml/model.pkl
```

The training script is located at:
```
ml/train.py
```

The training data used for this project is synthetic.

## Eligibility Score

The model returns a probability for the approval class.

I use that probability to calculate the eligibility score:

```
approval probability × 100 = eligibility score
```

For the application decision, the current threshold is 65%.

- 65 or higher -> Approved
- Below 65 -> Rejected

The threshold is part of the application logic and can be changed depending on the requirements of the system.

## API Endpoints

### GET /

Basic endpoint to check that the application is running.

Example response:
```json
{
  "message": "Loan Eligibility Scoring API is running"
}
```

### GET /health

Health check endpoint.

Example response:
```json
{
  "status": "healthy"
}
```

### POST /predict

This is the main endpoint of the application.

Example request:
```json
{
  "income": 85000,
  "loan_amount": 200000,
  "credit_score": 740,
  "employment_years": 8,
  "existing_debt": 25000,
  "dependents": 2,
  "education": "Graduate",
  "self_employed": "No"
}
```

Example response:
```json
{
  "eligibility_score": 26.29,
  "decision": "Rejected",
  "model_prediction": 0
}
```

The exact score depends on the trained model and the input values.

### GET /applications

Returns the applicants that have been stored in the database.

### GET /applications/{applicant_id}

Returns an applicant along with the scoring results associated with that applicant.

For example:

```
GET /applications/1
```

can return the applicant details and their scoring history.

## Database

The application uses PostgreSQL for storing data.

There are two main tables.

### applicants

Stores the information submitted with the loan application.

Fields include:

- id
- income
- loan_amount
- credit_score
- employment_years
- existing_debt
- dependents
- education
- self_employed
- created_at

### scoring_results

Stores the result produced by the model.

Fields include:

- id
- applicant_id
- eligibility_score
- decision
- model_prediction
- model_version
- created_at

An applicant can have multiple scoring results, which allows the application to keep a history of model evaluations.

## Running the Project Locally

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd loan_eligibility-apii
```

### 2. Create a virtual environment

On Windows:
```bash
python -m venv venv
```

Activate it:
```bash
.\venv\Scripts\Activate.ps1
```

On macOS/Linux:
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set the database connection

Create a .env file in the project root:

```
DATABASE_URL=your_postgresql_connection_string
```

There is an .env.example file in the repository showing the expected format.

Do not commit your actual .env file.

### 5. Start the API

```bash
uvicorn app.main:app --reload
```

The API will be available at:
```
http://127.0.0.1:8000
```

## Swagger Documentation

FastAPI automatically generates API documentation.

After starting the application, open:
```
http://127.0.0.1:8000/docs
```

The Swagger UI can be used to send requests to the API and test the endpoints.

ReDoc is also available at:
```
http://127.0.0.1:8000/redoc
```

## Running with Docker

The application can also be run as a Docker container.

Build the image:
```bash
docker build -t loan-eligibility-api .
```

Run the container:
```bash
docker run -d \
  --name loan_api \
  --env-file .env \
  -p 8000:8000 \
  loan-eligibility-api
```

Check the container:
```bash
docker ps
```

Then check the health endpoint:
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy"
}
```

## Docker Compose

The repository also includes a docker-compose.yml.

Start the application with:
```bash
docker compose up -d --build
```

Stop it with:
```bash
docker compose down
```

## Testing

The project includes API tests using pytest.

Run:
```bash
pytest -v
```

The tests cover:

- Root endpoint
- Health endpoint
- Prediction endpoint
- Invalid credit score
- Invalid income
- Retrieving applications

The current test suite passes successfully.

## Deployment

The application is deployed to an AWS EC2 instance using Docker.

The deployed setup uses:

- AWS EC2 for the application
- Docker for running the API
- Supabase PostgreSQL for the database

The Docker container runs the FastAPI application and connects to PostgreSQL using the DATABASE_URL environment variable.

The container is configured with:
```
--restart unless-stopped
```

so it can automatically restart if the container stops.

## Environment Variables

The application currently uses one main environment variable:

```
DATABASE_URL=your_postgresql_connection_string
```

The actual database credentials are kept outside the source code.

The following files are excluded from Git:

- .env
- .env.docker

A safe example is provided as:
```
.env.example
```

## Example Request Using curl

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "income": 85000,
    "loan_amount": 200000,
    "credit_score": 740,
    "employment_years": 8,
    "existing_debt": 25000,
    "dependents": 2,
    "education": "Graduate",
    "self_employed": "No"
  }'
```

Example response:
```json
{
  "eligibility_score": 26.29,
  "decision": "Rejected",
  "model_prediction": 0
}
```

## Things I Learned From This Project

This project gave me hands-on experience connecting several parts of a backend application together instead of working with them separately.

Some of the main areas were:

- Building REST APIs with FastAPI
- Validating API requests with Pydantic
- Integrating a scikit-learn model into an API
- Working with PostgreSQL and SQLAlchemy
- Saving prediction history
- Containerizing an application with Docker
- Deploying a containerized application to AWS EC2
- Connecting an application to a hosted PostgreSQL database
- Writing API tests with pytest
- Using FastAPI's OpenAPI documentation

## Future Improvements

Some things I would add if I continued developing the project:

- Add authentication and authorization
- Add API versioning
- Add database migrations with Alembic
- Add better logging and monitoring
- Add CI/CD with GitHub Actions
- Add model performance monitoring
- Add model explainability
- Add a frontend dashboard
- Add more comprehensive unit and integration tests
- Move production secrets to a dedicated secrets manager

## Disclaimer

This project is for learning and demonstration purposes.

The training data is synthetic, and the model should not be used to make actual lending or financial decisions.

A real lending system would require proper financial datasets, extensive model validation, security controls, fairness testing, regulatory compliance, and human oversight.

## Author

Madhav Reddy Gundaram

M.S. in Computer Science & Information Technology

## Deploy on Vercel (free)

1. Import this repo at vercel.com/new and press **Deploy**. Vercel finds the FastAPI app in `app/main.py` by itself.
2. In the project, open **Storage → Create Database → Neon**, connect it to the project, then **Redeploy**. Vercel adds `DATABASE_URL` for you.
3. Open `https://<your-project>.vercel.app/docs` to try `/predict` in the browser.

`DATABASE_URL` is the only setting and it is optional: without it the API runs on a temporary SQLite file, so predictions still work but history is not kept.
