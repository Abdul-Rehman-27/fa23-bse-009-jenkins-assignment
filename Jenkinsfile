pipeline {
    agent { label 'fa23-bse-009-linux' }

    triggers {
        pollSCM('H/2 * * * *')   // SCM polling every ~2 minutes
    }

    options {
        timestamps()
        buildDiscarder(logRotator(numToKeepStr: '20'))
    }

    environment {
        REPORT_URL = 'http://host.docker.internal:5001/report'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                sh 'git log -1 --oneline'
            }
        }

        stage('Environment Check') {
            steps {
                echo "Job name     : ${env.JOB_NAME}"
                echo "Build number : ${env.BUILD_NUMBER}"
                echo "Agent name   : ${env.NODE_NAME}"
                sh 'hostname && pwd && python3 --version'
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements.txt
                '''
            }
        }

        stage('Test') {
            steps {
                // A failing test marks the build FAILED but lets later stages still run
                catchError(buildResult: 'FAILURE', stageResult: 'FAILURE') {
                    sh '''
                        . venv/bin/activate
                        mkdir -p reports
                        python -m pytest tests -v --junitxml=reports/junit.xml
                    '''
                }
            }
        }

        stage('Generate Report') {
            steps {
                sh '''
                    . venv/bin/activate
                    export GIT_COMMIT=$(git rev-parse HEAD)
                    python generate_report.py reports/junit.xml reports/report.json
                '''
            }
        }

        stage('Archive Artifacts') {
            steps {
                archiveArtifacts artifacts: 'reports/*', allowEmptyArchive: false, fingerprint: true
            }
        }

        stage('Send Report') {
            steps {
                sh '''
                    curl -sS -X POST -H "Content-Type: application/json" \
                         --data @reports/report.json "$REPORT_URL"
                '''
            }
        }
    }

    post {
        always { echo "Pipeline finished with result: ${currentBuild.currentResult}" }
    }
}
