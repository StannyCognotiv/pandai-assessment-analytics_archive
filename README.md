# To perform a database migration after modifying tables

First ensure db container is running

`docker-compose up --build`

Then generate the migration file: 

`docker exec -it pandai_assessment_advanced_analytics alembic revision --autogenerate -m "Migration desc"`

Next, apply the migration to the database:
`docker exec -it pandai_assessment_advanced_analytics alembic upgrade head`