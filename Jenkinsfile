pipeline {
    agent any

    options {
        disableConcurrentBuilds()
    }

    triggers {
        githubPush()
    }

    environment {
        IMAGE = "asna154/taskboard:build-${BUILD_NUMBER}"
        KUBECONFIG = '/var/lib/jenkins/.kube/config'
    }

    stages {
        stage('Build image') {
            steps {
                sh 'echo "RESPONSE_DELAY is $(cat RESPONSE_DELAY)"'
                sh 'docker build -t "$IMAGE" .'
            }
        }
        stage('Push to Docker Hub') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub', usernameVariable: 'DH_USER', passwordVariable: 'DH_TOKEN')]) {
                    sh 'echo "$DH_TOKEN" | docker login -u "$DH_USER" --password-stdin'
                    sh 'docker push "$IMAGE"'
                }
            }
        }
        stage('Deploy to K3s') {
            steps {
                sh 'kubectl set image deployment/web web="$IMAGE"'
                sh 'kubectl rollout status deployment/web --timeout=180s'
            }
        }
    }

    post {
        always {
            sh 'docker logout || true'
            sh 'docker image prune -af --filter "until=24h" || true'
        }
    }
}
