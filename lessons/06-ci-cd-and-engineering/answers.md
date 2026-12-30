# 06 answers

**1.**
1. `tests/web`. The UI does not depend on which database is used, and browsers take time to install. The API and database tests are where a difference would show.
2. The `server` fixture reads `TEST_DATABASE_URL` and starts the API with `DATABASE_URL` set to it: `env = {**os.environ, "DATABASE_URL": db_url}`.
3. The same `server` fixture.
4. On the workflow run's page, under **Artifacts**: `reports-sqlite` or `reports-postgres`.

**2.** If the server did not start, or a test had a typing mistake, tests would also "fail". The script demands that the expected tests fail, that they fail on an assertion, and that no other test fails.

**4.** In the `tests-sqlite` job, add the folder to the command:
```yaml
      - name: Run tests
        run: >
          pytest tests/api tests/db tests/web tests/practice
          --html=reports/report.html --self-contained-html
          --junitxml=reports/junit.xml
```

**6.**
1. Keep a few critical UI tests on every pull request and run the full set on `main` or every night. Also consider running them in parallel. The cost: some UI bugs are found later.
2. Good: less noise from real environment problems. Bad: it hides flaky tests and also real bugs that appear only sometimes, such as race conditions. If you use retries, report which tests needed one, and treat those as defects.
