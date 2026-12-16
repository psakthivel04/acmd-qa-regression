// QA regression job. It does NOT build anything; it tests what is deployed in the QA environment.
//
// QA learns the deployed versions from the test environment: here as build parameters (some teams
// call an API instead - see the optional DEPLOYED_VERSIONS_URL). The job writes them to versions.json
// and lets Smart Tests resolve each (component, version) to the release build that produced it.
//
// REQUIRES: `record deployment --file`, the Unify plugin's build listener, and this job's folder
// opted out of the plugin so it does not create duplicate builds.
pipeline {
  agent any
  parameters {
    string(name: 'CM_RES_PROCESS', defaultValue: '', description: 'Deployed version, e.g. 6.8.2')
    string(name: 'CM_RES_DIST_EXPEDIAEC', defaultValue: '', description: 'Deployed version, e.g. 6.11.2')
    string(name: 'ACMD_BOOKING', defaultValue: '', description: 'Deployed version, e.g. 3.2.2')
    string(name: 'DEPLOYED_VERSIONS_URL', defaultValue: '', description: 'Optional: API returning {"COMPONENT": "version"}; overrides the parameters')
    // Local testing only: SMART_TESTS_ENABLED is set by the plugin for multibranch GitHub jobs, so a
    // plain Pipeline job never gets it. Tick this to run the Smart Tests path anyway.
    booleanParam(name: 'FORCE_SMART_TESTS', defaultValue: false, description: 'Run the Smart Tests path even when SMART_TESTS_ENABLED is not true (local testing)')
    string(name: 'SUBSET_TARGET', defaultValue: '40%', description: 'Share of estimated test time the subset must cover, e.g. 30%, 40%, 80%')
    string(name: 'BREAK_BOOKING', defaultValue: '0', description: 'Set to 1 to make the booking validation test fail on purpose (gives the model a failure tied to booking)')
    string(name: 'SMART_TESTS_BASE_URL', defaultValue: 'http://localhost:8090', description: 'Smart Tests endpoint (local testing)')
  }
  environment {
    // The CLI and pytest both come from this virtualenv. subset shells out to `pytest`, so the
    // virtualenv must be on PATH and not just referenced by absolute path.
    VENV = '/Users/psakthivel/IdeaProjects/smart-tests-cli/.venv/bin'
    PATH = "/Users/psakthivel/IdeaProjects/smart-tests-cli/.venv/bin:${env.PATH}"
  }
  stages {
    stage('Checkout QA tests') {
      steps { checkout scm }
    }
    stage('Collect deployed versions') {
      steps {
        script {
          if (params.DEPLOYED_VERSIONS_URL?.trim()) {
            // curl writes the API's JSON straight to the file, so no Pipeline Utility Steps plugin
            sh "curl -sf '${params.DEPLOYED_VERSIONS_URL}' > versions.json"
          } else {
            def deployed = [
              CM_RES_PROCESS       : params.CM_RES_PROCESS,
              CM_RES_DIST_EXPEDIAEC: params.CM_RES_DIST_EXPEDIAEC,
              ACMD_BOOKING         : params.ACMD_BOOKING,
            ].findAll { k, v -> v?.trim() }
            if (deployed.isEmpty()) {
              error 'No deployed versions were given. Set at least one component version parameter.'
            }
            def body = deployed.collect { k, v -> "  \"${k}\": \"${v.trim()}\"" }.join(',\n')
            writeFile file: 'versions.json', text: "{\n${body}\n}\n"
          }
          sh 'cat versions.json'
        }
      }
    }
    stage('Link deployed builds and select tests') {
      steps {
        script {
          if (env.SMART_TESTS_ENABLED != 'true' && !params.FORCE_SMART_TESTS) {
            echo 'Smart Tests not enabled: running the full regression'
            sh 'python3 -m pytest regression --junitxml=TEST-regression.xml || true'
            return
          }
          withCredentials([string(credentialsId: 'smart-tests-token', variable: 'SMART_TESTS_TOKEN')]) {
            withEnv(["SMART_TESTS_BASE_URL=${params.SMART_TESTS_BASE_URL}"]) {
              sh '''#!/bin/bash
                set -euo pipefail

                # 1. map each (component, version) to the release build and set deployment:qa:<component>
                smart-tests record deployment --environment qa --file versions.json

                # 2. create the QA build with those release builds as components.
                #    --branch is required with --no-commit-collection (the CLI crashes without it).
                smart-tests record build --build "qa-${BUILD_TAG//[\\/%]/-}" --no-commit-collection \
                  --branch main --include-environment qa

                # 3. subset works from a session, not a build, so open one first
                smart-tests record session --build "qa-${BUILD_TAG//[\\/%]/-}" \
                  --test-suite regression > session.txt

                # 4. choose tests from the changes inside the deployed versions. Locally the component
                #    commits are not ingested, so subset may select everything or nothing; fall back to
                #    the full suite rather than failing the job.
                : > subset.txt
                if smart-tests subset --session "$(cat session.txt)" --target "${SUBSET_TARGET:-40%}" pytest regression > subset.txt; then
                  cat subset.txt
                else
                  echo 'subset produced no selection'
                  : > subset.txt
                fi
                # Run only the selected tests; with no selection, run the whole suite.
                if [ -s subset.txt ]; then
                  echo "Running $(wc -l < subset.txt | tr -d ' ') selected tests"
                  python3 -m pytest $(cat subset.txt) --junitxml=TEST-regression.xml || true
                else
                  echo 'Running the full suite'
                  python3 -m pytest regression --junitxml=TEST-regression.xml || true
                fi
              '''
            }
          }
        }
      }
    }
  }
  post {
    always {
      junit testResults: 'TEST-regression.xml', allowEmptyResults: true
      archiveArtifacts artifacts: 'versions.json,subset.txt', allowEmptyArchive: true
    }
  }
}
