FROM public.ecr.aws/lambda/python:3.11

COPY requirements.txt .
RUN pip install --upgrade pip
RUN pip install -r requirements.txt --no-cache-dir

COPY src/ ${LAMBDA_TASK_ROOT}/

CMD ["handler.lambda_handler"]
