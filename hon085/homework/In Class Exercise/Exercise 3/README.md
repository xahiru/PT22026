# Exercise 3 · Rollbook

Rollbook is a student directory for a local classroom demonstration. PHP runs in Apache on port 8083. It connects to MySQL through the Compose service name `db`. Only Apache publishes a host port.

## Start the two containers

With Docker Desktop running in Linux container mode, open PowerShell in this folder.

```powershell
docker compose up -d --build --wait
docker compose ps
```

Open [Rollbook](http://127.0.0.1:8083/). The first start loads six fictional records from `database/init.sql`. The database health check reads the students table before Apache starts. The app health check requests the directory, which uses PHP's PDO extension to read the rows.

## Try the four operations

1. Click **Add student**. Enter **Sam Lee**, **ST-1007**, **sam.lee@example.org**, **Design** and **Year 1**. Submit the form. Use another ID and email if these are taken.
2. Search for **ST-1007**. Select **Design** to narrow the list, then clear the filters.
3. Click the pencil beside Sam. Change the year to **Year 2** and select **Save changes**.
4. Run the commands below. Reload the directory and confirm Sam still appears in Year 2.
5. Click the trash icon next to Sam. Review the name and ID, then confirm deletion. Search for **ST-1007** again to check that the record is gone.

```powershell
docker compose stop
docker compose up -d --wait
docker compose ps
docker compose logs --tail 10 app
```

The named volume `student_data` also survives `docker compose down`. Adding `-v` would delete that volume and its student records.

## Optional automated test

Run `python verify.py` with Python 3 to check the forms, validation and deletion using a temporary record. To test persistence across container replacement, use the following sequence instead.

```powershell
python verify.py --keep
docker compose down
docker compose up -d --wait
```

Run the exact `python verify.py --resume` command printed by the first step. It looks up the generated ID, verifies the saved edits and removes the temporary student.

## Files and safe use

- `app/index.php` handles forms, validation, prepared SQL statements and rendering.
- `app/directory.js` filters the visible student list. `app/style.css` controls desktop and mobile layouts.
- `Dockerfile` installs PDO MySQL and copies the application into Apache. Rebuild after editing the source.
- `docker-compose.yml` configures the two services, health checks and storage. Run `docker compose down` to finish.

This classroom example has no user accounts. Keep it on localhost and use fictional data. Compose includes a local demo password. To override it, set `STUDENTS_DB_PASSWORD` before the first start and keep the same value for the lifetime of that volume. MySQL initializes accounts and sample data only on an empty volume.
