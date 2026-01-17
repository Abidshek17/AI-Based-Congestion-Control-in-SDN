
#!/bin/bash
set -e
cd docker
docker compose down -v
echo "🛑 Stack stopped and volumes removed."
