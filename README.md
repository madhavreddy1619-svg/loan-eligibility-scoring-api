Loan Eligibility Scoring API

A FastAPI application that uses a machine learning model to evaluate loan applications and return an

eligibility score and decision.

The application stores applicant information and scoring results in PostgreSQL. It is containerized with

Docker and deployed on AWS EC2.

What this project does

A user sends loan application details to the API, such as income, loan amount, credit score, employment

history, and existing debt.

The API then:

Validates the request.

Sends the application to the trained machine learning model.

Gets the probability of approval.

Converts that probability into an eligibility score.

Returns an Approved or Rejected decision.

Saves the applicant and scoring result in PostgreSQL.

The project also keeps the scoring result and model version so that previous application results can be

retrieved later.

Tech Stack

Python 3.10

FastAPI

Pydantic

scikit-learn

Pandas

NumPy

SQLAlchemy

PostgreSQL

Supabase

Docker

AWS EC2

Uvicorn

pytest

1\.

2\.

3\.

4\.

5\.

6\.

•

•

•

•

•

•

•

•

•

•

•

•

•

1

Project Structure

loan\_eligibility-apii/

│

├── app/

│ ├── \_\_init\_\_.py

│ ├── main.py

│ ├── database.py

│ ├── models.py

│ └── schemas.py

│

├── ml/

│ ├── loan\_data.csv

│ ├── model.pkl

│ ├── predict.py

│ └── train.py

│

├── tests/

│ └── test\_api.py

│

├── .dockerignore

├── .env.example

├── .gitignore

├── Dockerfile

├── docker-compose.yml

├── requirements.txt

└── README.md

Machine Learning

I used a Random Forest classifier for the loan prediction part of the project.

The model uses these features:

Income

Loan amount

Credit score

Employment years

Existing debt

Dependents

Education

Self-employed status

The categorical fields are encoded using OneHotEncoder , and the preprocessing and model are kept

together in a scikit-learn pipeline.

•

•

•

•

•

•

•

•

2

The trained pipeline is saved as:

ml/model.pkl

The training script is located at:

ml/train.py

The training data used for this project is synthetic.

Eligibility Score

The model returns a probability for the approval class.

I use that probability to calculate the eligibility score:

approval probability × 100 = eligibility score

For the application decision, the current threshold is 65%.

65 or higher -> Approved

Below 65 -> Rejected

The threshold is part of the application logic and can be changed depending on the requirements of the

system.

API Endpoints

GET /

Basic endpoint to check that the application is running.

Example response:

{

"message": "Loan Eligibility Scoring API is running"

}

3

GET /health

Health check endpoint.

Example response:

{

"status": "healthy"

}

POST /predict

This is the main endpoint of the application.

Example request:

{

"income": 85000,

"loan\_amount": 200000,

"credit\_score": 740,

"employment\_years": 8,

"existing\_debt": 25000,

"dependents": 2,

"education": "Graduate",

"self\_employed": "No"

}

Example response:

{

"eligibility\_score": 26.29,

"decision": "Rejected",

"model\_prediction": 0

}

The exact score depends on the trained model and the input values.

GET /applications

Returns the applicants that have been stored in the database.

4

GET /applications/{applicant\_id}

Returns an applicant along with the scoring results associated with that applicant.

For example:

GET /applications/1

can return the applicant details and their scoring history.

Database

The application uses PostgreSQL for storing data.

There are two main tables.

applicants

Stores the information submitted with the loan application.

Fields include:

id

income

loan\_amount

credit\_score

employment\_years

existing\_debt

dependents

education

self\_employed

created\_at

scoring\_results

Stores the result produced by the model.

Fields include:

id

applicant\_id

eligibility\_score

decision

model\_prediction

model\_version

•

•

•

•

•

•

•

•

•

•

•

•

•

•

•

•

5

created\_at

An applicant can have multiple scoring results, which allows the application to keep a history of model

evaluations.

Running the Project Locally

1\. Clone the repository

git clone <YOUR\_GITHUB\_REPOSITORY\_URL>

cd loan\_eligibility-apii

2\. Create a virtual environment

On Windows:

python -m venv venv

Activate it:

.\\venv\\Scripts\\Activate.ps1

On macOS/Linux:

python3 -m venv venv

source venv/bin/activate

3\. Install dependencies

pip install -r requirements.txt

4\. Set the database connection

Create a .env file in the project root:

DATABASE\_URL=your\_postgresql\_connection\_string

There is an .env.example file in the repository showing the expected format.

Do not commit your actual .env file.

•

6

5\. Start the API

uvicorn app.main:app --reload

The API will be available at:

http://127.0.0.1:8000

Swagger Documentation

FastAPI automatically generates API documentation.

After starting the application, open:

http://127.0.0.1:8000/docs

The Swagger UI can be used to send requests to the API and test the endpoints.

ReDoc is also available at:

http://127.0.0.1:8000/redoc

Running with Docker

The application can also be run as a Docker container.

Build the image:

docker build -t loan-eligibility-api .

Run the container:

docker run -d

\--name loan\_api

\--env-file .env

\-p 8000:8000

loan-eligibility-api

Check the container:

7

docker ps

Then check the health endpoint:

curl http://localhost:8000/health

Expected response:

{

"status": "healthy"

}

Docker Compose

The repository also includes a docker-compose.yml .

Start the application with:

docker compose up -d --build

Stop it with:

docker compose down

Testing

The project includes API tests using pytest.

Run:

pytest -v

The tests cover:

Root endpoint

Health endpoint

Prediction endpoint

Invalid credit score

Invalid income

•

•

•

•

•

8

Retrieving applications

The current test suite passes successfully.

Deployment

The application is deployed to an AWS EC2 instance using Docker.

The deployed setup uses:

AWS EC2 for the application

Docker for running the API

Supabase PostgreSQL for the database

The Docker container runs the FastAPI application and connects to PostgreSQL using the DATABASE\_URL

environment variable.

The container is configured with:

\--restart unless-stopped

so it can automatically restart if the container stops.

Environment Variables

The application currently uses one main environment variable:

DATABASE\_URL=your\_postgresql\_connection\_string

The actual database credentials are kept outside the source code.

The following files are excluded from Git:

.env

.env.docker

A safe example is provided as:

.env.example

•

•

•

•

9

Example Request Using curl

curl -X POST http://localhost:8000/predict

\-H "Content-Type: application/json"

\-d '{

&#x20;"income": 85000,

&#x20;"loan\_amount": 200000,

&#x20;"credit\_score": 740,

&#x20;"employment\_years": 8,

&#x20;"existing\_debt": 25000,

&#x20;"dependents": 2,

&#x20;"education": "Graduate",

&#x20;"self\_employed": "No"

}'

Example response:

{

"eligibility\_score": 26.29,

"decision": "Rejected",

"model\_prediction": 0

}

Things I Learned From This Project

This project gave me hands-on experience connecting several parts of a backend application together

instead of working with them separately.

Some of the main areas were:

Building REST APIs with FastAPI

Validating API requests with Pydantic

Integrating a scikit-learn model into an API

Working with PostgreSQL and SQLAlchemy

Saving prediction history

Containerizing an application with Docker

Deploying a containerized application to AWS EC2

Connecting an application to a hosted PostgreSQL database

Writing API tests with pytest

Using FastAPI's OpenAPI documentation

•

•

•

•

•

•

•

•

•

•

10

Future Improvements

Some things I would add if I continued developing the project:

Add authentication and authorization

Add API versioning

Add database migrations with Alembic

Add better logging and monitoring

Add CI/CD with GitHub Actions

Add model performance monitoring

Add model explainability

Add a frontend dashboard

Add more comprehensive unit and integration tests

Move production secrets to a dedicated secrets manager

Disclaimer

This project is for learning and demonstration purposes.

The training data is synthetic, and the model should not be used to make actual lending or financial

decisions.

A real lending system would require proper financial datasets, extensive model validation, security controls,

fairness testing, regulatory compliance, and human oversight.

Author

Madhav Reddy Gundaram

M.S. in Computer Science \& Information Technology



