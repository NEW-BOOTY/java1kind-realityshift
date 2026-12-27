test:
	python -m unittest discover -s tests -v

check:
	python -m compileall -q src tests
	python -m realityshift.cli self-test
