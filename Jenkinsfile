// QA regression job. It does NOT build anything; it tests what is deployed in the QA environment.
//
// QA learns the deployed versions from the test environment: here as build parameters (some teams call an
// API instead - see the optional DEPLOYED_VERSIONS_URL). The job writes them to versions.json and lets
// Smart Tests resolve each (component, version) to the release build that produced it.
//
// REQUIRES (not yet implemented, see README): `record deployment --file`, the Unify plugin's build
// listener, and this job's folder opted out of the plugin so it does not create duplicate builds.
pipeline {
  agent any
  parameters {
    string(name: 'CM_RES_PROCESS', defaultValue: '', description: 'Deployed version, e.g. 6.8.2')
    string(name: 'CM_RES_DIST_EXPEDIAEC', defaultValue: '', description: 'Deployed version, e.g. 6.11.2')
    string(name: 'ACMD_BOOKING', defaultValue: '', description: 'Deployed version, e.g. 3.2.2')
    string(name: 'DEPLOYED_VERSIONS_URL', defaultValue: '', description: 'Optional: API returning {"COMPONENT": "version"}; overrides the parameters')
  }
  stages {
    stage('Checkout QA tests') {
      steps { checkout scm }
    }
    stage('Collect deployed versions') {
      steps {
        script {
          def versions
          if (params.DEPLOYED_VERSIONS_URL?.trim()) {
            versions = readJSON(text: sh(script: "curl -sf '${params.DEPLOYED_VERSIONS_URL}'", returnStdout: true))
          } else {
            versions = [
              CM_RES_PROCESS       : params.CM_RES_PROCESS,
              CM_RES_DIST_EXPEDIAEC: params.CM_RES_DIST_EXPEDIAEC,
              ACMD_BOOKING         : params.ACMD_BOOKING,
            ].findAll { k, v -> v?.trim() }
          }
          writeJSON file: 'versions.json', json: versions, pretty: 2
          sh 'cat versions.json'
        }
      }
    }
    stage('Link deployed builds and select tests') {
      steps {
        script {
          if (env.SMART_TESTS_ENABLED != 'true') {
            echo 'Smart Tests not enabled: running the full regression'
            sh 'python3 -m pytest regression --junitxml=TEST-regression.xml || true'
            return
          }
          withSmartTests {
            sh '''
              source /Users/psakthivel/IdeaProjects/smart-tests-cli/.venv/bin/activate
              # 1. map each (component, version) to the release build and set deployment:qa:<component>
              smart-tests record deployment --environment qa --file versions.json
              # 2. create the QA build with those release builds as components
              smart-tests record build --build "qa-${BUILD_TAG//[\\/%]/-}" --no-commit-collection --include-environment qa
              # 3. choose tests from the changes inside the deployed versions
              smart-tests subset --from-jenkins --target 80% pytest regression > subset.txt
              cat subset.txt
              python3 -m pytest $(cat subset.txt) --junitxml=TEST-regression.xml || true
            '''
          }
        }
      }
    }
  }
  post {
    always {
      junit testResults: 'TEST-regression.xml', allowEmptyResults: true
    }
  }
}
