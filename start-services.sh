#!/bin/bash

# Ports for each service
USER_PORT=8001
PRODUCT_PORT=8002
ORDER_PORT=8003
PAYMENT_PORT=8004
NOTIFICATION_PORT=8005
GATEWAY_PORT=8000

PIDS=()

cleanup() {
    echo ""
    echo "Stopping all services..."
    for pid in "${PIDS[@]}"; do
        kill "$pid" 2>/dev/null
    done
    wait
    echo "All services stopped."
    exit 0
}

trap cleanup SIGINT SIGTERM

start_service() {
    local name=$1
    local dir=$2
    local venv=$3
    local port=$4

    if [ ! -d "$dir/$venv" ]; then
        echo "ERROR: venv not found at $dir/$venv — run: cd $dir && python3 -m venv $venv && $venv/bin/pip install -r requirements.txt"
        exit 1
    fi

    echo "Starting $name on port $port..."

    (
        cd "$dir"
        source "$venv/bin/activate"
        uvicorn src.main:app --host 0.0.0.0 --port "$port" --reload 2>&1 | sed "s/^/[$name] /"
    ) &

    PIDS+=($!)
}

start_service "user-service"         "user-service"         "venv"  $USER_PORT
start_service "product-service"      "product-service"      "venv"  $PRODUCT_PORT
start_service "order-service"        "order-service"        ".venv" $ORDER_PORT
start_service "payment-service"      "payment-service"      "venv"  $PAYMENT_PORT
start_service "notification-service" "notification-service" "venv"  $NOTIFICATION_PORT
start_service "api-gateway"          "api-gateway"          "venv"  $GATEWAY_PORT

echo ""
echo "All services running:"
echo "  api-gateway          -> http://localhost:$GATEWAY_PORT  (docs: http://localhost:$GATEWAY_PORT/docs)"
echo "  user-service         -> http://localhost:$USER_PORT     (docs: http://localhost:$USER_PORT/docs)"
echo "  product-service      -> http://localhost:$PRODUCT_PORT  (docs: http://localhost:$PRODUCT_PORT/docs)"
echo "  order-service        -> http://localhost:$ORDER_PORT    (docs: http://localhost:$ORDER_PORT/docs)"
echo "  payment-service      -> http://localhost:$PAYMENT_PORT  (docs: http://localhost:$PAYMENT_PORT/docs)"
echo "  notification-service -> http://localhost:$NOTIFICATION_PORT (docs: http://localhost:$NOTIFICATION_PORT/docs)"
echo ""
echo "Health check: http://localhost:$GATEWAY_PORT/health"
echo ""
echo "Press Ctrl+C to stop all services."
echo ""

wait
