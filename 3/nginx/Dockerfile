FROM nginx:alpine
LABEL maintainer="Ramil"
LABEL description="Лабораторная работа 3: Nginx на порту 8080"
WORKDIR /usr/share/nginx/html
COPY index.html .
RUN sed -i 's/80;/8080;/g' /etc/nginx/conf.d/default.conf
VOLUME ["/usr/share/nginx/html"]
EXPOSE 8080
CMD ["nginx", "-g", "daemon off;"]
