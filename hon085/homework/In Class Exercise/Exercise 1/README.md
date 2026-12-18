# Exercise 1 • Personal portfolio

Home, About, Projects and Contact are sections on one responsive page. The skyline is an original SVG. The navigation and copy button use plain JavaScript. Nginx serves only `site/`.

Run from this directory in PowerShell.

```powershell
docker build -t hon085-portfolio .
docker run -d --name hon085-portfolio -p 127.0.0.1:8081:80 hon085-portfolio
docker ps --filter name=hon085-portfolio
```

Open [the site](http://127.0.0.1:8081), follow Projects and try Copy profile link under Contact. Port 8081 on this computer forwards to port 80 inside Nginx.

## Remove, rebuild and run again

```powershell
docker stop hon085-portfolio
docker rm hon085-portfolio
docker build -t hon085-portfolio .
docker run -d --name hon085-portfolio -p 127.0.0.1:8081:80 hon085-portfolio
docker ps --filter name=hon085-portfolio
```

Refresh the page. After the demonstration, use `docker stop hon085-portfolio` and later `docker start hon085-portfolio`.
