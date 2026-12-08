set -eu
mkdir -p /bench/results
ab -n 1000 -c 10 http://nginx/sample.html > /bench/results/nginx-static.txt
ab -n 1000 -c 10 http://wsgi:8081/sample.html > /bench/results/gunicorn-static.txt
ab -n 1000 -c 10 http://wsgi:8081/dynamic > /bench/results/gunicorn-dynamic.txt
ab -n 1000 -c 10 http://nginx/benchmark/dynamic > /bench/results/nginx-proxy.txt
ab -n 1 -c 1 http://nginx/benchmark/cached > /dev/null
ab -n 1000 -c 10 http://nginx/benchmark/cached > /bench/results/nginx-cache.txt
