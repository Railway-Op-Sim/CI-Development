FROM python:3.15-slim-trixie
RUN apt-get update -y && \
    apt-get upgrade -y && \
    apt-get install git -y --no-install-recommends && \
    apt-get clean
RUN python3 -m pip install gitpython tabulate typing toml semver --no-cache
COPY scripts/git_merge_ttb.py /etc/git_merge_ttb
COPY scripts/metabuild.py /etc/metabuild
RUN chmod +x /etc/git_merge_ttb && \
    chmod +x /etc/metabuild
RUN ln -s /etc/git_merge_ttb /usr/bin/git_merge_ttb && \
    ln -s /etc/metabuild /usr/bin/metabuild
