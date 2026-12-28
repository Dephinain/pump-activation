## Summary
A recreation of work I did for a remote pump activation feature.

Primarily handwritten, but using AI tools (claude code) to close the syntax gap between my main C#/.NET stack and Python's brand new (to me) syntax.


## Endpoints

Has two main endpoints, /token and /pump-activation.

/token does exactly as its name implies, and generates the requester an access token so long as their client id and client secret are accepted as valid.

/pump-activation, protected by access requiring that token, utilizes an in-memory broker to stand in for sending the request to the POS. The store hangs onto the transaction IDs so a duplicate isn't sent twice.



## Running Locally

Copy the .env.example keys to an actual .env file. Generate the values, hash the secret, then run `uv run fastapi dev`.


## Running Tests

uv must be installed to run the test suite.

In order to run the test suite, you need to run 'uv run pytest' in the terminal.

Running uv run pytest for the first time will automatically install pytest for you.