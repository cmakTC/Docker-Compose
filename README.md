# Launch Instructions

To deploy this application, make sure to include your environmental variables to access the sql database.
Then make sure docker is installed in your environment.
Open your local terminal and move into the directory your project is stored in.
Run the command:
Then run this command to configure your environment

docker compose config --quiet

Then this command will build your images and launch your containers from the compose.yml file and

docker compose up -d --build

You can use the curl command with POST and the body to add data with your titles. Changing it to a GET with no body will retrieve the issues.

curl -i -X POST http://127.0.0.1:8080/issues \ 
-H 'Content-Type: application/json' \
-d '{"title":"Jenkins build failed"}'

The url is on 127.0.0.1 and port 8080.
