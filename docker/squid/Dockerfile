FROM ubuntu:latest

ENV DEBIAN_FRONTEND=noninteractive

# Install squid-openssl and dependencies
RUN apt-get update && apt-get install -y \
    squid-openssl \
    openssl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Initialize the certificate storage
RUN mkdir -p /var/lib/squid && \
    if [ -f /usr/lib/squid/security_file_certgen ]; then \
        /usr/lib/squid/security_file_certgen -c -s /var/lib/squid/ssl_db -M 4MB; \
    else \
        echo "Error: security_file_certgen not found" && exit 1; \
    fi

RUN chown -R proxy:proxy /var/lib/squid

# Copy configuration
COPY squid.conf /etc/squid/squid.conf

# Fix permissions
RUN mkdir -p /var/cache/squid && \
    chown -R proxy:proxy /etc/squid /var/cache/squid

# Copy entrypoint
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

# Switch to proxy user
USER proxy

ENTRYPOINT ["/entrypoint.sh"]
