.PHONY: serve test bench docker-up docker-down

serve:
	node server.js

test:
	npm test

bench:
	node scripts/bench_sim.js

docker-up:
	docker build -t fuli-yingmeng . && docker run --rm -p 127.0.0.1:3000:3000 -e HOST=0.0.0.0 fuli-yingmeng
