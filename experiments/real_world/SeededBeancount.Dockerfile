FROM veridicta-beancount-validator:3.2.3

USER root
COPY seed_beancount_balance.py /seed_beancount_balance.py
RUN python /seed_beancount_balance.py
USER 65534:65534
WORKDIR /tmp
