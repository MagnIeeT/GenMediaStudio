ifneq (,$(wildcard ./.env.local))
	include .env.local
	export
endif

api:
	gcloud run services proxy genmedia-api --project=$(PROJECT_ID) --region=$(REGION) --port=5001

deploy:
	gcloud run deploy genstudio --project=$(PROJECT_ID) --region=$(REGION) --source=. --allow-unauthenticated
