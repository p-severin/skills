FROM python:3.12-slim-bookworm
COPY --from=ghcr.io/astral-sh/uv:0.13.12 /uv /usr/local/bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv lock --check && uv sync --no-dev --frozen
ENV PATH="/app/.venv/bin:$PATH"

ARG CHROMIUM=0
ARG CHROME=0
ARG CAMOUFOX=0
RUN if [ "$CHROMIUM" = 1 ]; then playwright install --with-deps chromium; fi
RUN if [ "$CHROME" = 1 ]; then patchright install --with-deps chrome; fi
RUN if [ "$CAMOUFOX" = 1 ]; then playwright install-deps firefox && camoufox fetch; fi

COPY scrapy.cfg ./
COPY base/ base/
ENTRYPOINT ["scrapy"]
CMD ["list"]
