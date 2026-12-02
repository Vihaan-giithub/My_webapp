from flask import Flask, render_template, request, redirect, session, copy_current_request_context
from vsearch import search4letters
from markupsafe import escape
from DBcm import UseDataBase, ConnectionError, CredentialsError, SQLError
from checker import check_logged_in
from time import sleep
from threading import Thread

app = Flask(__name__)

dbconfig = {
        'host': '127.0.0.1',
        'user': 'vsearch',
        'password': 'Vsearch@2580',
        'database': 'vsearchlogDB',}



@app.route('/login')
def do_login():
    session['logged_in'] = True
    return 'You are now logged in!'

@app.route('/logout')
def do_logout():
    session.pop('logged_in')
    return 'You are now logged out!'


@app.route('/')
def hello() -> str:
    return redirect('/entry')
@app.route('/search4', methods=['POST'])
def do_search() -> str:
    @copy_current_request_context
    def log_request(req: 'flask_request', res: str) -> None:
        sleep(15)
        with UseDataBase(dbconfig) as cursor:        
            _SQL = """insert into log
                    (phrase, letters, ip, browser_string, results)
                    values
                    (%s, %s, %s, %s, %s)"""
            ua = req.user_agent.string
            if 'Edg' in ua:
                browser = 'Edge'
            elif 'Chrome' in ua:
                browser = 'Chrome'
            elif 'Firefox' in ua:
                browser = 'Firefox'             
            elif 'Safari' in ua:
                browser = 'Safari'
            else:
                browser = ua or 'Unknown'

            cursor.execute(_SQL, (req.form['phrase'],
                                req.form['letters'],
                                req.remote_addr,
                                browser,
                                res,))
    phrase = request.form['phrase']
    letters = request.form['letters']
    title = 'Here are your results:'
    results = str(search4letters(phrase, letters))
    try:
        t = Thread(target=log_request, args=(request, results))
        t.start()
    except Exception as err:
        print('***** Logging failed with this error:', str(err))
    return render_template('results.html', the_title=title,
                           the_phrase=phrase,
                           the_letters=letters,
                           the_results=results,)
@app.route('/viewlog')
@check_logged_in
def view_the_log() -> 'html':
    titles = ('Phrase', 'Letters', 'Remote address', 'Browser', 'Results')
    try:
        with UseDataBase(dbconfig) as cursor:
            _SQL = """select phrase, letters, ip, browser_string, results
                      from log"""
            cursor.execute(_SQL)
            contents = cursor.fetchall()
    except Exception as err:
        print('Something went wrong:', str(err))
    except CredentialsError as err:
        print('Is your database user or password wrong?:', str(err))
        contents = []
    except ConnectionError as err:
        print('Is your database not on?:', str(err))
        contents = []
    except SQLError as err:
        print('Something went wrong with the SQL execution:', str(err))
    except SQLError as err:
        print('Something went wrong with the SQL execution:', str(err))
        contents = []
    return render_template('viewlog.html', the_title='View Log',
                           the_row_titles=titles,
                           the_data=contents,), 'Error' 

@app.route('/entry')
def entry_page() -> 'html':
    return render_template('entry.html', the_title='Welcome to search4letters on the web!')

app.secret_key = 'YouWillNeverGuessMySecretkey'



if __name__ == '__main__':
    app.run(debug=True) 