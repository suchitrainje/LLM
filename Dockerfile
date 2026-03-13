FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Run the CLI by default in interactive mode 
# You can override this to `python cli.py --test` using docker-compose
CMD ["python", "cli.py"]
