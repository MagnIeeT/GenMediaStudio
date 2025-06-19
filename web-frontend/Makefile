ifneq (,$(wildcard ./.env.local))
	include .env.local
	export
endif

deploy:
	gcloud run deploy genstudio --project=$(PROJECT_ID) --region=$(REGION) --source=. --allow-unauthenticated
