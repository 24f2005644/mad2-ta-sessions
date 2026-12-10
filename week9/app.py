from flask import Flask, render_template, request
import time
from tasks import add as add_task, mul
from mail_task import send_email

app = Flask(__name__)


@app.route('/')
def hello():

    time.sleep(5)
    return 'Hello, World!'


@app.route('/check')
def send_mail_sync_route():


    start = time.time()
    time.sleep(5)
    elapsed = round(time.time() - start, 2)
    return f"Done in {elapsed}"


@app.route('/ping')
def ping():
    return f"pong at {time.strftime('%H:%M:%S')}"


@app.route('/add/<int:x>/<int:y>')
def add(x, y):

    # result = add_task(x, y)
    result1 = add_task.delay(x, y)
    result2 = mul.delay(x, y)
    # return f"Task submitted. Task ID: {result.id} , Status: {result.status}"
    # return f"Task submitted. result: {result}"

    return render_template('results.html', tasks=[result1, result2])

@app.route("/status/<task_id>")
def status(task_id):

    result = add_task.AsyncResult(task_id)

    return {
        "task_id": task_id,
        "status": result.status,
        "result": result.result if result.successful() else None
    }




#send mail route
@app.route('/send-mail', methods=['GET', 'POST'])
def send_mail_route():
    if request.method == 'GET':
        return render_template('mail.html')

    to = request.form['to']
    subject = request.form['subject']
    body = request.form['body']


    result = send_email.delay(to, subject, body)  # Returns immediately, worker sends the mail

    return render_template('results.html', tasks=[result], x=None, y=None, elapsed=None)


if __name__ == '__main__':
    app.run(debug = True)
    # app.run(debug = True, threaded = False)
