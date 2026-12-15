test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara918 demo

serve:
	./bin/ara918 serve

grafico:
	./bin/ara918 grafico

assets:
	python3 tools/make_assets.py

check: test demo grafico
	./bin/ara918 grafico /tmp/grafico-918-check.svg
	diff assets/grafico.svg /tmp/grafico-918-check.svg

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
