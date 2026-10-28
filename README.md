# Autonomus-Credit-Risk-

1. git add backend/app/agents/customer_agent.py
2. git commit -m "Update test customer agent"
3. git push origin main

4. To run the Redis you first have to install WSL and inside the WSL install UBuntu distri
5. Them inside the WSL terminal install the redis using

6. curl -fsSL https://packages.redis.io/gpg | sudo gpg --dearmor -o /usr/share/keyrings/redis-archive-keyring.gpg

echo "deb [signed-by=/usr/share/keyrings/redis-archive-keyring.gpg] https://packages.redis.io/deb $(lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/redis.list

sudo apt-get update
sudo apt-get install redis

Then after installing we need to run the redis server :   redis-server --daemonize yes

Then check for the server to run using :   redis-cli
or : 127.0.0.1:6379> ping

If the server runs it will PONG. Then the redish is up for using in the caching 
