import hashlib
import os
from flask import Flask, render_template, request, flash, redirect, session, url_for 
from werkzeug.utils import secure_filename
from flask_paginate import Pagination
from neo4j import GraphDatabase

app = Flask(__name__)
app.secret_key = 'Bumaa'
URI = 'bolt://localhost:7687'
AUTH = ('neo4j', '20041218')
MOVIE_IMG = os.path.join('static', 'movies')
app.config['UPLOAD_FOLDER'] = MOVIE_IMG

@app.route("/", methods=['POST', 'GET'])
@app.route("/search/<string:nam>/<int:edate>/<int:ddate>", methods=['POST', 'GET'])
def index(nam = None, edate = None, ddate = None):
    if request.method == 'GET':
        print(nam)
        ner = ""
        if nam != None and nam != "a":
            ner = f" AND tolower(m.title) CONTAINS '{nam}'"
        da = ""
        if edate != 0 and ddate != 0 and edate != None and ddate != None:
            da = f" AND m.released >= {edate} AND m.released <= {ddate} "
        lim = ""
        if nam == None and edate == None:
            lim = "LIMIT 6"
        with GraphDatabase.driver(uri= URI, auth= AUTH) as con:
            rows , summary, keys = con.execute_query(f"""
            match(m:Movie) 
            WHERE 1 = 1  {ner}  {da}
            return m.image as image ,
            m.title as title, m.released as released, id(m) as id ORDER BY(id(m)) asc {lim}""")

        lent = len(rows)
        page = int(request.args.get('page', 1))
        start = (page - 1) * 2
        paginate = Pagination(page = page, per_page = 2, total = len(rows), css_framework = 'bootstrap4')
        with GraphDatabase.driver(uri= URI, auth= AUTH) as con:
            rows , summary, keys = con.execute_query(f"""
            match(m:Movie) 
            WHERE 1 = 1  {ner}  {da}
            return m.image as image ,
            m.title as title, m.released as released, id(m) as id ORDER BY(id(m)) desc
            SKIP {start} LIMIT {2}
            """)
            
        return render_template('index.html',movies = rows,length = lent, pg = paginate)
    elif request.method == 'POST':
        nam1 = request.form['title']
        nam1 = nam1.lower()
        ner1 = 'a'
        if nam1 != 'a' and nam1:
            ner1 = ""
            ner1 += nam1
        edate1 = int(request.form['ehdate'])
        ddate1 = int(request.form['dudate'])
        print(ner1)
        return redirect(f"/search/{ner1}/{edate1}/{ddate1}")
    
@app.route("/actor", methods=['POST', 'GET'])
@app.route("/actor/search/<string:nam>", methods=['POST', 'GET'])
def get_actor(nam = None):
    if request.method == 'GET':
        ner = ""
        if nam != None and nam != "a":
            ner = f" AND tolower(m.name) CONTAINS '{nam}'"
        da = ""
        with GraphDatabase.driver(uri= URI, auth= AUTH) as con:
            rows , summary, keys = con.execute_query(f"""
            match(m)-[r:ACTED_IN] -> (mo) 
            WHERE 1 = 1  {ner}  {da}
            return m.image as image ,
            m.name as title, COLLECT(id(m)) as aid""")
        
        lent = len(rows)
        page = int(request.args.get('page', 1))
        start = (page - 1) * 3
        paginate = Pagination(page = page, per_page = 3, total = len(rows), css_framework = 'bootstrap4')
        with GraphDatabase.driver(uri= URI, auth= AUTH) as con:
            rows , summary, keys = con.execute_query(f"""
            match(m)-[r:ACTED_IN] -> (mo) 
            WHERE 1 = 1  {ner}  {da}
            return m.image as image ,
            m.name as name, COLLECT(id(m)) as aid
            SKIP {start} LIMIT {3}
            """)
            
        return render_template('Actor.html',actors = rows,length = lent, pg = paginate)
    elif request.method == 'POST':
        nam1 = request.form['aname']
        nam1 = nam1.lower()
        ner1 = 'a'
        if nam1 != 'a' and nam1:
            ner1 = ""
            ner1 += nam1
        return redirect(f"/actor/search/{ner1}")


@app.route("/director", methods=['POST', 'GET'])
@app.route("/director/search/<string:nam>", methods=['POST', 'GET'])
def get_director(nam = None):
    if request.method == 'GET':
        ner = ""
        if nam != None and nam != "a":
            ner = f" AND tolower(m.name) CONTAINS '{nam}'"
        da = ""
        with GraphDatabase.driver(uri= URI, auth= AUTH) as con:
            rows , summary, keys = con.execute_query(f"""
            match(m) - [r:DIRECTED] -> (mo)
            WHERE 1 = 1  {ner}  {da}
            return m.image as image ,
            m.name as title, COLLECT(id(m)) as did """)
        
        lent = len(rows)
        page = int(request.args.get('page', 1))
        start = (page - 1) * 3
        paginate = Pagination(page = page, per_page = 3, total = len(rows), css_framework = 'bootstrap4')
        with GraphDatabase.driver(uri= URI, auth= AUTH) as con:
            rows , summary, keys = con.execute_query(f"""
            match(m) - [r:DIRECTED] -> (mo)
            WHERE 1 = 1  {ner}  {da}
            return m.image as image ,
            m.name as name, COLLECT(id(m)) as did
            SKIP {start} LIMIT {3}
            """)
            
        return render_template('Director.html',actors = rows,length = lent, pg = paginate)
    elif request.method == 'POST':
        nam1 = request.form['aname']
        nam1 = nam1.lower()
        ner1 = 'a'
        if nam1 != 'a' and nam1:
            ner1 = ""
            ner1 += nam1
        return redirect(f"/director/search/{ner1}")

@app.route("/writer", methods=['POST', 'GET'])
@app.route("/writer/search/<string:nam>", methods=['POST', 'GET'])
def get_writer(nam = None):
    if request.method == 'GET':
        ner = ""
        if nam != None and nam != "a":
            ner = f" AND tolower(m.name) CONTAINS '{nam}'"
        da = ""
        with GraphDatabase.driver(uri= URI, auth= AUTH) as con:
            rows , summary, keys = con.execute_query(f"""
            match(m) - [r:WROTE] -> (mo)
            WHERE 1 = 1  {ner}  {da}
            return m.image as image ,
            m.name as title, COLLECT(id(m))as wid """)
        
        lent = len(rows)
        page = int(request.args.get('page', 1))
        start = (page - 1) * 3
        paginate = Pagination(page = page, per_page = 3, total = len(rows), css_framework = 'bootstrap4')
        with GraphDatabase.driver(uri= URI, auth= AUTH) as con:
            rows , summary, keys = con.execute_query(f"""
            match(m) - [r:WROTE] -> (mo)
            WHERE 1 = 1  {ner}  {da}
            return m.image as image ,
            m.name as name, COLLECT(id(m)) as wid
            SKIP {start} LIMIT {3}
            """)
            
        return render_template('Writer.html',actors = rows,length = lent, pg = paginate)
    
    elif request.method == 'POST':
        nam1 = request.form['aname']
        nam1 = nam1.lower()
        ner1 = 'a'
        if nam1 != 'a' and nam1:
            ner1 = ""
            ner1 += nam1
        return redirect(f"/writer/search/{ner1}")


@app.route("/producer", methods=['POST', 'GET'])
@app.route("/producer/search/<string:nam>", methods=['POST', 'GET'])
def get_producer(nam = None):
    if request.method == 'GET':
        ner = ""
        if nam != None and nam != "a":
            ner = f" AND tolower(m.name) CONTAINS '{nam}'"
        da = ""
        with GraphDatabase.driver(uri= URI, auth= AUTH) as con:
            rows , summary, keys = con.execute_query(f"""
            match(m) - [r:PRODUCED] -> (mo)
            WHERE 1 = 1  {ner}  {da}
            return m.image as image ,
            m.name as title, COLLECT(id(m)) as pid """)
        
        lent = len(rows)
        page = int(request.args.get('page', 1))
        start = (page - 1) * 3
        paginate = Pagination(page = page, per_page = 3, total = len(rows), css_framework = 'bootstrap4')
        with GraphDatabase.driver(uri= URI, auth= AUTH) as con:
            rows , summary, keys = con.execute_query(f"""
            match(m) - [r:PRODUCED] -> (mo)
            WHERE 1 = 1  {ner}  {da}
            return m.image as image ,
            m.name as name, COLLECT(id(m)) as pid
            SKIP {start} LIMIT {3}
            """)
            
        return render_template('Producer.html',actors = rows,length = lent, pg = paginate)
    
    elif request.method == 'POST':
        nam1 = request.form['aname']
        nam1 = nam1.lower()
        ner1 = 'a'
        if nam1 != 'a' and nam1:
            ner1 = ""
            ner1 += nam1
        return redirect(f"/producer/search/{ner1}")


@app.route("/producer/<int:producer_id>", methods=['GET', 'POST'])
def producer_detail(producer_id):
    if request.method == 'GET':
        with GraphDatabase.driver(uri=URI , auth = AUTH) as con:
            row, sm , key = con.execute_query(f"""
                MATCH(m:Movie)<-[r:PRODUCED] - (p:Person) where id(p) = {producer_id}
                    return p.name as name, m.title as title, p.image as image, id(m) as mid, p.born as born
                                                """)
            return render_template("producer_detail.html", movie = row)

@app.route("/actor/<int:actor_id>", methods=['GET', 'POST'])
def actor_detail(actor_id):
    if request.method == 'GET':
        with GraphDatabase.driver(uri=URI , auth = AUTH) as con:
            row, sm , key = con.execute_query(f"""
                MATCH(m:Movie)<-[r:ACTED_IN] - (p:Person) where id(p) = {actor_id}
                    return p.name as name, m.title as title, p.image as image, id(m) as mid , p.born as born, r.role as role
                                                """)
            return render_template("Actor_detail.html", movie = row )
        
@app.route("/writer/<int:writer_id>", methods=['GET', 'POST'])
def writer_detail(writer_id):
    if request.method == 'GET':
        with GraphDatabase.driver(uri=URI , auth = AUTH) as con:
            row, sm , key = con.execute_query(f"""
                MATCH(m:Movie)<-[r:WROTE] - (p:Person) where id(p) = {writer_id}
                    return p.name as name, m.title as title, p.image as image, id(m) as mid, p.born as born
                                                """)
            return render_template("writer_detail.html", movie = row)
    

@app.route("/director/<int:director_id>", methods=['GET', 'POST'])
def director_detail(director_id):
    if request.method == 'GET':
        with GraphDatabase.driver(uri=URI , auth = AUTH) as con:
            row, sm , key = con.execute_query(f"""
                MATCH(m:Movie)<-[r:DIRECTED] - (p:Person) where id(p) = {director_id}
                    return p.name as name, m.title as title, p.image as image, id(m) as mid, p.born as born
                                                """)
            return render_template("director_detail.html", movie = row)
    
@app.route("/movie/<int:movie_id>/<string:email>", methods=['GET', 'POST'])
def movie_detail(movie_id, email):
    if request.method == 'GET':
        with GraphDatabase.driver(uri=URI , auth = AUTH) as con:
            row, sm , key = con.execute_query(f"""
            MATCH(m:Movie)<-[r:REVIEWED] - (p) where id(m) = {movie_id}
                return r.comment as comment ,p.fname as name, r.rating as rating
                                                """)
        comments = []
        rating = 0
        for r in row:
            if r['rating']:
                rating += r['rating']
            comment = r['comment'] if r['comment'] else []  
            for c in comment:
                comments.append({'comment': c, 'name': r['name']})
        if rating != 0:
            rating = rating / (len(row))
        with GraphDatabase.driver(uri=URI , auth = AUTH) as con:
            row1, sm , key = con.execute_query(f"""
                match(m:Movie) where id(m) = {movie_id}
                    return m.title as title ,m.released as released, m.image as image
                                                """)
            row, sm , key = con.execute_query(f"""
                match(m:Movie) <- [r] - (p) where id(m) = {movie_id}
                    return m.title as title ,m.released as released, m.image as image,p.name as name,type(r) as type 
                    , id(p) as id, r.role as role
                                                """)
        movie = row1[0]
        directed = []
        acted_in = []
        written = []
        produced = []
        for r in row:
            if r['type'] == 'ACTED_IN':
                acted_in.append({"name":r['name'],"aid": r['id'],"role":r['role']})
            elif r['type'] == 'DIRECTED':
                directed.append({"name":r['name'],"did": r['id']})
            elif r['type'] == 'PRODUCED':
                produced.append({"name":r['name'],"pid": r['id']})
            elif r['type'] == 'WROTE':
                written.append({"name":r['name'],"wid": r['id']})
        det = {'movie':movie,'directed' : directed, 'acted' : acted_in, 'written' : written, 'produced' : produced, 'rating' : rating}
        return render_template(f"Movie_detail.html", email = email,comments = comments,movie = movie, det = det)
    elif request.method == 'POST':
        com = request.form['text']
        rating =request.form['rating']
        rating = int(rating[0])
        with GraphDatabase.driver(uri=URI , auth = AUTH) as con:
            row, sm , key = con.execute_query(f"""
                MATCH (m:Movie), (p:Person) where id(m) = {movie_id}
                and p.email = '{email}'
                MERGE (p)-[r:REVIEWED]->(m)
                SET r.comment = coalesce(r.comment, []) + ['{com}'] , r.rating = {rating} 
                RETURN m.id
                                                """)
        return redirect(f'/movie/{movie_id}/{email}')

@app.route('/register', methods = ['POST','GET'])
def register():
    if request.method == 'GET':
        return render_template("register.html")
    else:
        email = request.form['email']
        fname = request.form['fname']
        lname = request.form['lname']
        pw = request.form['password']
        rpw = request.form['rePassword']
        with GraphDatabase.driver(uri=URI , auth = AUTH) as con:
            row, sm , key = con.execute_query(f"""
            MATCH(p:Person) where p.email = '{email}' return p.email as mail
                                              """)
        if len(row) > 0:
            flash('red')
            flash(f"{email} address already registered!!!")
            return redirect('/register')
        hashedPass = hashlib.sha256(pw.encode()).hexdigest()
        with GraphDatabase.driver(uri=URI, auth=AUTH) as con:
            rw, sm, k = con.execute_query(f"""
                CREATE (p:Person) SET p.email='{email}', 
                p.password='{hashedPass}', p.userRole = 1, p.fname = '{fname}', p.lname = '{lname}'
                return p
                """)
        if rw:
            flash('green')
            flash(f"{email} address registered succesfully")
            return redirect('/login')
@app.route('/login',methods = ['POST','GET'])
def login():
    if request.method == 'GET':
        return render_template("signin.html")
    else:
        email = request.form['email']
        pw = request.form['password']
        pw = hashlib.sha256(pw.encode()).hexdigest()

        with GraphDatabase.driver(uri=URI, auth=AUTH) as con:
            row, sm, key = con.execute_query(f"""
            MATCH(p:Person) WHERE p.email = '{email}' 
            AND p.password = '{pw}' 
            RETURN p.fname AS fname, p.email AS mail,p.userRole as role
            """)

        if row:  
            email = row[0]['mail']
            name = row[0]['fname']
            role = row[0]['role']
            session['email'] = [email,name,role]
            return redirect(url_for('index',email=email))
        else:
            flash('red')
            flash('Email or password is incorrect')
            return redirect('/login')
        
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

@app.route('/addmovie',methods = ['GET','POST'])
def add_movie():
    if request.method == 'GET':
        return render_template('add_movie.html')
    elif request.method == 'POST':
        title = request.form['title']
        released = request.form['released']
        imgname = title + '.jpg'
        image = request.files['image']
        image_path = os.path.join('static/movies', imgname)
        image.save(image_path)
        print(imgname)
        with GraphDatabase.driver(uri=URI , auth = AUTH) as con:
            row, sm , key = con.execute_query(f"""
                Create(m:Movie) set m.title = '{title}', m.released = {released},
                m.image = '{imgname}' return m.title as title
                                              """)
        return redirect('/addmovie')

@app.route('/addperson',methods = ['GET','POST'])
def add_person():
    if request.method == 'GET':
        return render_template('person_add.html')
    elif request.method == 'POST':
        name = request.form['name']
        born = request.form['born']
        imgname = name + '.jpg'
        image = request.files['image']
        image_path = os.path.join('static/actor', imgname)
        image.save(image_path)
        print(imgname)
        with GraphDatabase.driver(uri=URI , auth = AUTH) as con:
            row, sm , key = con.execute_query("""
                Create(p:Person) set p.name = '{name}', p.born = '{born}' , 
                p.image = '{imgname}' return p.name as name
                                              """)
        return redirect('/addperson')

@app.route('/relatePersonMovie',methods = ['GET','POST'])
def relate_Person_movie():
    if request.method == 'GET':
        with GraphDatabase.driver(uri=URI , auth = AUTH) as con:
            row, sm , key = con.execute_query(f"""
                match(p:Person) return p.name as name, id(p) as pid
                                              """)
            
            row1, sm , key = con.execute_query(f"""
                match(m:Movie) return m.title as title, id(m) as mid
                                              """)
            
        persons = row
        movies = row1
        return render_template('relate_m_p.html',movies = movies, persons = persons)
    elif request.method == 'POST':
        person = int(request.form['pid'])
        movie = int(request.form['mid'])
        role = request.form['role']
        if role == "ACTED_IN":
            dur = request.form['roles']
            dur = dur.split(',')
            with GraphDatabase.driver(uri=URI , auth = AUTH) as con:
                row, sm , key = con.execute_query(f"""
                    Match(p:Person),(m:Movie) where id(p) = {person} and id(m) = {movie}
                    MERGE (p) - [r:{role}] -> (m)
                    SET r.role = coalesce(r.role, []) + {dur}
                    return p, m, r
                                                """)
        else:
            with GraphDatabase.driver(uri=URI , auth = AUTH) as con:
                row, sm , key = con.execute_query(f"""
                    Match(p:Person),(m:Movie) where id(p) = {person} and id(m) = {movie}
                    MERGE (p) - [r:{role}] -> (m)
                    return p, m, r
                                                """)
        return redirect('/relatePersonMovie')

    
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')   

if __name__=='__main__':
    app.run(debug=True, port = 5001)