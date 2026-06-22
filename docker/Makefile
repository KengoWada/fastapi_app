.PHONY: up
up:
	@docker compose -f docker-compose.yaml up -d
.PHONY: down
down:
	@docker compose -f docker-compose.yaml down --remove-orphans

.PHONY: kill
kill:
	@docker compose -f docker-compose.yaml down --remove-orphans --volumes
