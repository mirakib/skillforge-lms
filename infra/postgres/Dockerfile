# syntax=docker/dockerfile:1
FROM debian:13.8-slim AS build

RUN apt-get update && apt-get install -y --no-install-recommends \
    bison build-essential bzip2 ca-certificates flex libicu-dev libkrb5-dev \
    libldap-dev liblz4-dev libpam0g-dev libreadline-dev libselinux1-dev libssl-dev \
    libzstd-dev pkg-config uuid-dev zlib1g-dev

ADD --checksum=sha256:9cf136a703d8ee2f83465c43be4e9e8e7930c82b0bfba13be7e2537be769ac55 \
    https://ftp.postgresql.org/pub/source/v17.12/postgresql-17.12.tar.bz2 /tmp/postgresql.tar.bz2

RUN tar -xjf /tmp/postgresql.tar.bz2 -C /tmp
WORKDIR /tmp/postgresql-17.12
RUN CFLAGS='-O2 -fstack-protector-strong -fstack-clash-protection' \
    CPPFLAGS='-D_FORTIFY_SOURCE=3' LDFLAGS='-Wl,-z,relro,-z,now,-z,noexecstack' \
    ./configure --prefix=/opt/postgresql/17 --with-icu --with-ssl=openssl \
      --with-ldap --with-gssapi --with-pam --with-selinux --with-lz4 --with-zstd \
      --with-uuid=e2fs --with-system-tzdata=/usr/share/zoneinfo \
      --without-libxml --without-libxslt && \
    make -j2 world-bin && make install-world-bin DESTDIR=/package

RUN install -d /package/DEBIAN /package/usr/share/doc/postgresql-17 && \
    install -m 0644 COPYRIGHT /package/usr/share/doc/postgresql-17/copyright && \
    printf '%s\n' 'Package: postgresql-17' 'Source: postgresql-17' \
      'Version: 17.12-1learnhub1' 'Architecture: amd64' \
      'Depends: libc6 (>= 2.41), libgssapi-krb5-2, libicu76, libldap2, liblz4-1, libpam0g, libreadline8t64, libselinux1, libssl3t64, libuuid1, libzstd1, tzdata, zlib1g' \
      'Maintainer: LearnHub' 'Description: PostgreSQL 17 for LearnHub, built without optional XML support' \
      > /package/DEBIAN/control && \
    dpkg-deb --root-owner-group --build /package /postgresql-17.deb

FROM dhi.io/postgres:17-debian13@sha256:d6ef886c25d940343dc160f4d1e652c504b8a05f2349b146d631008e34e32870 AS upstream

FROM debian:13.8-slim AS assemble
COPY --from=upstream / /runtime/

# Remove the original binaries and their XML/JIT dependencies before installing the replacement package.
RUN --mount=type=bind,from=build,source=/postgresql-17.deb,target=/tmp/postgresql-17.deb \
    dpkg --root=/runtime --purge postgresql-17 postgresql-client-17 libllvm19 libxslt1.1 libxml2 && \
    rm -rf /runtime/opt/postgresql/17 && \
    dpkg --root=/runtime --install /tmp/postgresql-17.deb && \
    for package in postgresql-client-17 libllvm19 libxslt1.1 libxml2; do \
      rm -f "/runtime/var/lib/dpkg/status.d/$package"; \
    done && \
    dpkg-query --admindir=/runtime/var/lib/dpkg --status postgresql-17 \
      > /runtime/var/lib/dpkg/status.d/postgresql-17

FROM scratch
COPY --from=assemble /runtime/ /
LABEL org.opencontainers.image.title="LearnHub PostgreSQL" \
      org.opencontainers.image.version="17.12" \
      org.opencontainers.image.source="https://www.postgresql.org/ftp/source/v17.12/"

ENV LANG=en_US.UTF-8 LANGUAGE=en_US:en LC_ALL=en_US.UTF-8 \
    PATH=/opt/postgresql/17/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin \
    PGDATA=/var/lib/postgresql/17/data PG_MAJOR=17 PG_MINOR=12

USER 70:70
EXPOSE 5432
STOPSIGNAL SIGINT
ENTRYPOINT ["/usr/local/bin/docker-entrypoint.sh"]
CMD ["postgres"]
