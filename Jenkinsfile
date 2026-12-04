pipeline {
    agent any

    parameters {
        string(name: 'REPO_URL', defaultValue: 'https://github.com/sdasdxcz12ds/cicd-demo-app.git', description: 'URL своего Fork')
        string(name: 'GIT_BRANCH', defaultValue: 'master', description: 'Ветка для Checkout')
        booleanParam(name: 'RUN_TESTS', defaultValue: true, description: 'Запускать тесты')
        booleanParam(name: 'DEPLOY', defaultValue: false, description: 'Разрешить локальный деплой')
        string(name: 'APP_PORT', defaultValue: '18080', description: 'Порт хоста (1024-65535)')
    }

    options {
        disableConcurrentBuilds()
    }

    environment {
        LANG = 'C.UTF-8'
        LC_ALL = 'C.UTF-8'
    }

    stages {
        stage('Checkout') {
            steps {
                deleteDir()
                checkout([$class: 'GitSCM',
                          branches: [[name: "refs/heads/${params.GIT_BRANCH}"]],
                          userRemoteConfigs: [[url: params.REPO_URL]]])
                script {
                    env.SHORT_SHA = sh(script: 'git rev-parse --short HEAD', returnStdout: true).trim()
                }
                sh '''
                    {
                      echo "SHA=$(git rev-parse HEAD)"
                      echo "BRANCH=$GIT_BRANCH"
                      echo "BUILD_NUMBER=$BUILD_NUMBER"
                    } | tee build-info.txt
                '''
            }
        }

        stage('Validate') {
            steps {
                script {
                    if (!params.REPO_URL?.trim()) { error('REPO_URL пустой') }
                    if (!params.GIT_BRANCH?.trim()) { error('GIT_BRANCH пустой') }

                    def port = params.APP_PORT?.trim()
                    if (!(port ==~ /[0-9]{4,5}/) || port.toInteger() < 1024 || port.toInteger() > 65535) {
                        error("APP_PORT должен быть целым числом 1024-65535, получено: '${params.APP_PORT}'")
                    }
                    env.PORT = port

                    if (params.DEPLOY && !params.RUN_TESTS) {
                        error('Запрещено: DEPLOY=true при RUN_TESTS=false. Деплой без тестов не выполняется.')
                    }

                    ['src/calculator.py', 'src/server.py', 'tests', 'requirements.txt',
                     'Dockerfile', '.dockerignore', 'ansible/deploy.yml'].each { f ->
                        if (!fileExists(f)) { error("Не найден обязательный файл: ${f}") }
                    }
                }
            }
        }

        stage('Lint') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/pip install -q -r requirements.txt
                    .venv/bin/flake8 src tests
                '''
            }
        }

        stage('Test') {
            when { expression { params.RUN_TESTS } }
            steps {
                sh '''
                    .venv/bin/coverage run -m unittest discover -s tests -v
                    .venv/bin/coverage report
                    .venv/bin/coverage xml -o coverage.xml
                '''
            }
        }

        stage('Build Image') {
            steps {
                script {
                    env.IMAGE = "student-app:${env.BUILD_NUMBER}-${env.SHORT_SHA}"
                }
                sh '''
                    docker build -t "$IMAGE" .
                    echo "IMAGE=$IMAGE" | tee -a build-info.txt
                '''
            }
        }

        stage('Deploy') {
            when { expression { params.DEPLOY } }
            steps {
                sh '''
                    ansible-playbook --syntax-check ansible/deploy.yml
                    ansible-playbook ansible/deploy.yml -e "image=$IMAGE" -e "app_port=$PORT"
                '''
            }
        }

        stage('Verify') {
            when { expression { params.DEPLOY } }
            steps {
                sh '''
                    response=$(curl --fail --silent --show-error "http://127.0.0.1:$PORT/health")
                    echo "$response"
                    echo "$response" | python3 -c 'import json,sys; sys.exit(json.load(sys.stdin) != {"status": "ok"})'
                '''
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'build-info.txt, coverage.xml', allowEmptyArchive: true
            echo "Итоговый статус: ${currentBuild.currentResult}"
        }
    }
}
