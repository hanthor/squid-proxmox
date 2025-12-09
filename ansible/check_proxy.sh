#!/bin/bash
echo "=========================================="
echo "      Proxy Diagnostic Script             "
echo "=========================================="
echo "Host: $(hostname)"
echo "Date: $(date)"
echo "User: $(whoami)"
echo "------------------------------------------"

echo "Checking Proxy Environment Variables..."
env | grep -i proxy
if [ $? -ne 0 ]; then
    echo "WARNING: No proxy environment variables found!"
fi
echo "------------------------------------------"

echo "Checking CA Trust..."
# Common paths for custom certs
LOCATIONS=(
    "/etc/pki/ca-trust/source/anchors/"
    "/usr/local/share/ca-certificates/"
    "/etc/ssl/certs/"
)
FOUND_CERT=false
for loc in "${LOCATIONS[@]}"; do
    if [ -d "$loc" ]; then
        echo "Searching in $loc..."
        # naive check for any file that might be the custom cert
        if find "$loc" -type f | grep -qE "\.crt|\.pem"; then
             echo "  Found certificates in $loc"
             find "$loc" -type f -name "*squid*" -o -name "*ca*" 
             FOUND_CERT=true
        fi
    fi
done
echo "------------------------------------------"

echo "Testing if CA is in the trust store..."
if command -v trust > /dev/null; then
    trust list | grep -i "squid"
    if [ $? -eq 0 ]; then
        echo "SUCCESS: Squid CA found in trust store."
    else
        echo "FAILURE: Squid CA NOT found in trust list!"
        echo "Try running 'update-ca-trust' on the host."
    fi
else
    echo "WARNING: 'trust' command not found. Cannot verify system store."
    # Fallback grep
    if [ -f /etc/pki/tls/certs/ca-bundle.crt ]; then
        grep -i "squid" /etc/pki/tls/certs/ca-bundle.crt && echo "found in bundle" || echo "not found in bundle"
    fi
fi
echo "------------------------------------------"

echo "Testing HTTP Connectivity (http://example.com)..."
http_code=$(curl -s -o /dev/null -w "%{http_code}" http://example.com)
if [ "$http_code" == "200" ] || [ "$http_code" == "301" ] || [ "$http_code" == "302" ]; then
    echo "SUCCESS: HTTP request returned $http_code"
else
    echo "FAILURE: HTTP request returned $http_code"
    curl -v http://example.com
fi
echo "------------------------------------------"

echo "Testing HTTPS Connectivity (https://google.com)..."
# Capture both stdout and stderr for verbose output on failure
out=$(curl -vI https://google.com 2>&1)
ret=$?
if [ $ret -eq 0 ]; then
    echo "SUCCESS: HTTPS request successful."
else
    echo "FAILURE: HTTPS request failed with exit code $ret."
    echo "Details:"
    echo "$out" | grep -E "error|cert|ssl|tls|handshake" -i
fi

echo "Certificate Issuer:"
echo "$out" | grep -i "issuer"
echo "------------------------------------------"

echo "Testing HTTPS Connectivity WITHOUT Verify (Insecure)..."
curl -k -I https://google.com > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "SUCCESS: HTTPS (insecure) request successful."
else
    echo "FAILURE: HTTPS (insecure) request failed."
fi
echo "=========================================="
