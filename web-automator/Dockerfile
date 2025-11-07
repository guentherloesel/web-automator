ARG PYTHON_VERSION=3.12
ARG DEBIAN_OS=slim-bookworm
ARG UPGRADE_PACKAGES=false

FROM --platform=${TARGETPLATFORM:-linux/amd64} ghcr.io/openfaas/of-watchdog:0.10.7 AS watchdog
FROM --platform=${TARGETPLATFORM:-linux/amd64} python:${PYTHON_VERSION}-${DEBIAN_OS} AS build

COPY --from=watchdog /fwatchdog /usr/bin/fwatchdog
RUN chmod +x /usr/bin/fwatchdog

ARG ADDITIONAL_PACKAGE
# Alternatively use ADD https:// (which will not be cached by Docker builder)

RUN apt-get update && apt-get install -qy \
    chromium \
    chromium-driver \
    fonts-liberation \
    curl \
    unzip \
    && if [ "${UPGRADE_PACKAGES}" = "true" ] || [ "${UPGRADE_PACKAGES}" = "1" ]; then apt-get upgrade -qy; fi \
    && apt-get install -qy --no-install-recommends gcc make ${ADDITIONAL_PACKAGE} \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

ARG UPGRADE_PACKAGES
ARG ADDITIONAL_PACKAGE
# Alternatively use ADD https:// (which will not be cached by Docker builder)

# Add non root user
RUN addgroup --system app \
    && adduser app --system --ingroup app --home /home/app \
    && chown app:app /home/app

USER app

ENV PATH=$PATH:/home/app/.local/bin

WORKDIR /home/app/

COPY --chown=app:app src/index.py .
USER root
RUN pip install --no-cache-dir \
    flask \
    waitress \
    tox==3.*

# Build the function directory and install any user-specified components
USER app

RUN mkdir -p function
RUN touch ./function/__init__.py
WORKDIR /home/app/
COPY --chown=app:app requirements.txt	.
RUN pip install --no-cache-dir --user -r requirements.txt

# install function code
USER root
COPY --chown=app:app src/handler.py	.
COPY --chown=app:app src/handler_test.py	.
COPY --chown=app:app src/consent_handler.py	.
COPY --chown=app:app src/webdriver.py	.
COPY --chown=app:app src/generate_simplified_html.py	.
COPY --chown=app:app src/restructure_html_ai.py	.
COPY --chown=app:app src/convert_images_to_base64.py	.
COPY --chown=app:app src/prompt.txt	.


FROM build AS test
ARG TEST_COMMAND=tox
ARG TEST_ENABLED=true
RUN [ "$TEST_ENABLED" = "false" ] && echo "skipping tests" || eval "$TEST_COMMAND"

FROM build AS ship
WORKDIR /home/app/

# configure WSGI server and healthcheck
USER app

ENV fprocess="python index.py"
ENV cgi_headers="true"
ENV mode="http"
ENV upstream_url="http://127.0.0.1:5000"

HEALTHCHECK --interval=5s CMD [ -e /tmp/.lock ] || exit 1

CMD ["fwatchdog"]
