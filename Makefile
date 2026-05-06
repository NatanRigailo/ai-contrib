.PHONY: install uninstall lint

install:
	python3 scripts/install.py

uninstall:
	python3 scripts/install.py --uninstall

lint:
	flake8 hooks/ scripts/ --max-line-length=120 --extend-ignore=E203
