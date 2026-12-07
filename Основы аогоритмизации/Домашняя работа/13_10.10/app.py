from flask import Flask, render_template, session, redirect, url_for, flash

app = Flask(__name__)
                                                                   
app.secret_key = 'change-me-to-something-random'


@app.route('/')
def index():
                                                    
                                       
    count = session.get('counter', 0)

                                           
    count += 1

                                   
    session['counter'] = count

                                   
    return render_template('index.html', count=count)


@app.route('/reset', methods=['POST'])
def reset():
                                      
    session.pop('counter', None)
    flash('Счётчик сброшен!', 'success')
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True)