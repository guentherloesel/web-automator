include .env
export

STACK=stack.yaml

.PHONY: build push deploy up all clean create-secret


all: build push wait deploy

build:
	@echo "Building functions..."
	faas-cli build -f $(STACK)

push:
	@echo "Pushing functions..."
	faas-cli push -f $(STACK)

wait:
	@echo "Waiting a moment before deploy..."
	sleep 2

deploy:
	@echo "Deploying functions..."
	faas-cli deploy -f $(STACK)


clean:
	@echo "Cleaning build artifacts..."
	rm -rf build/

create-secret-openai:
	@echo "Creating OpenAI API key secret..."
	@kubectl -n openfaas-fn create secret generic openai-api-key \
		--from-literal=OPENAI_API_KEY="$(OPENAI_API_KEY)" \
		--dry-run=client -o yaml | kubectl apply -f -