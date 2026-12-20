# Assignment Submission Portal – Jenkins CI (FA23-BSE-009)

Flask portal (name, registration number, assignment title, submission URL) with automated tests and a Jenkins
Controller/Agent CI pipeline running in Docker.

## Prerequisites
Docker Desktop (WSL 2 backend), Python 3.10+, Git.

## Run the app
```
python -m venv venv
venv\Scripts\activate          # Linux: source venv/bin/activate
pip install -r requirements.txt
python app.py                  # http://localhost:5000
```

## Run the tests
```
python -m pytest tests -v
```

## Start the local report receiver (outside Docker, before any pipeline run)
```
python report_receiver.py      # listens on 0.0.0.0:5001, saves to received_reports/
```

## Start Jenkins (Controller + Agent)
```
cd jenkins-docker
docker compose up -d controller
docker exec fa23-bse-009-jenkins-controller cat /var/jenkins_home/secrets/initialAdminPassword
```
1. Open http://localhost:8080, unlock, install suggested plugins, create admin user.
2. Manage Jenkins > Nodes > Built-In Node > Configure > Number of executors = 0.
3. Manage Jenkins > Nodes > New Node: name `fa23-bse-009-linux`, 1 executor,
   remote root `/home/jenkins/agent`, label `fa23-bse-009-linux`, launch by connecting to controller.
4. Copy the secret into `jenkins-docker/.env` as `AGENT_SECRET=<secret>`, then:
```
docker compose up -d --build agent
```
5. Create Pipeline job `fa23-bse-009-assignment-pipeline`: Pipeline script from SCM, Git, this repo,
   branch `*/main`, script path `Jenkinsfile`, Poll SCM `H/2 * * * *`.

## Pipeline
Checkout, Environment Check, Install Dependencies, Test, Generate Report, Archive Artifacts, Send Report.
A failed test marks the build FAILED, but the report is still generated, archived and sent to
`http://host.docker.internal:5001/report`.

Testing SCM polling