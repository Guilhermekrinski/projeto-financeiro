from flask import render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from .extensions import db
from .models import User, Account, Category, Transaction

def register_routes(app):

    @app.route("/")
    def index():
        return render_template("index.html")

    # User Routes
    @app.route("/register", methods=["GET", "POST"])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))
        if request.method == "POST":
            username = request.form["username"]
            password = request.form["password"]
            email = request.form["email"]
            
            if User.query.filter_by(username=username).first():
                flash("Nome de usuário já existe.", "danger")
                return redirect(url_for("register"))
            if User.query.filter_by(email=email).first():
                flash("Email já registrado.", "danger")
                return redirect(url_for("register"))

            new_user = User(username=username, password=password, email=email) # In a real app, hash the password!
            db.session.add(new_user)
            db.session.commit()
            flash("Registro bem-sucedido! Por favor, faça login.", "success")
            return redirect(url_for("login"))
        return render_template("register.html")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))
        if request.method == "POST":
            username = request.form["username"]
            password = request.form["password"]
            user = User.query.filter_by(username=username).first()

            if user and user.password == password: # In a real app, check hashed password!
                login_user(user)
                flash("Login bem-sucedido!", "success")
                return redirect(url_for("dashboard"))
            else:
                flash("Nome de usuário ou senha inválidos.", "danger")
        return render_template("login.html")

    @app.route("/logout")
    @login_required
    def logout():
        logout_user()
        flash("Você foi desconectado.", "info")
        return redirect(url_for("index"))

    @app.route("/dashboard")
    @login_required
    def dashboard():
        accounts = Account.query.filter_by(user_id=current_user.id).all()
        categories = Category.query.filter_by(user_id=current_user.id).all()
        transactions = Transaction.query.filter_by(user_id=current_user.id).order_by(Transaction.date.desc()).limit(5).all()
        return render_template("dashboard.html", accounts=accounts, categories=categories, transactions=transactions)

    # Account Routes
    @app.route("/accounts")
    @login_required
    def accounts():
        accounts = Account.query.filter_by(user_id=current_user.id).all()
        return render_template("accounts.html", accounts=accounts)

    @app.route("/add_account", methods=["GET", "POST"])
    @login_required
    def add_account():
        if request.method == "POST":
            name = request.form["name"]
            initial_balance = float(request.form["initial_balance"])
            new_account = Account(name=name, balance=initial_balance, user_id=current_user.id)
            db.session.add(new_account)
            db.session.commit()
            flash("Conta adicionada com sucesso!", "success")
            return redirect(url_for("accounts"))
        return render_template("add_account.html")

    @app.route("/edit_account/<int:account_id>", methods=["GET", "POST"])
    @login_required
    def edit_account(account_id):
        account = Account.query.filter_by(id=account_id, user_id=current_user.id).first_or_404()
        if request.method == "POST":
            account.name = request.form["name"]
            # Balance update logic might be more complex, for now, direct edit is simplified
            db.session.commit()
            flash("Conta atualizada com sucesso!", "success")
            return redirect(url_for("accounts"))
        return render_template("edit_account.html", account=account)

    @app.route("/delete_account/<int:account_id>", methods=["POST"])
    @login_required
    def delete_account(account_id):
        account = Account.query.filter_by(id=account_id, user_id=current_user.id).first_or_404()
        if account.transactions: # Business rule: Cannot delete account with transactions
            flash("Não é possível deletar uma conta que possui transações associadas.", "danger")
            return redirect(url_for("accounts"))
        db.session.delete(account)
        db.session.commit()
        flash("Conta deletada com sucesso!", "success")
        return redirect(url_for("accounts"))

    # Category Routes
    @app.route("/categories")
    @login_required
    def categories():
        categories = Category.query.filter_by(user_id=current_user.id).all()
        return render_template("categories.html", categories=categories)

    @app.route("/add_category", methods=["GET", "POST"])
    @login_required
    def add_category():
        if request.method == "POST":
            name = request.form["name"]
            if Category.query.filter_by(name=name, user_id=current_user.id).first():
                flash("Categoria com este nome já existe.", "danger")
                return redirect(url_for("add_category"))
            new_category = Category(name=name, user_id=current_user.id)
            db.session.add(new_category)
            db.session.commit()
            flash("Categoria adicionada com sucesso!", "success")
            return redirect(url_for("categories"))
        return render_template("add_category.html")

    @app.route("/edit_category/<int:category_id>", methods=["GET", "POST"])
    @login_required
    def edit_category(category_id):
        category = Category.query.filter_by(id=category_id, user_id=current_user.id).first_or_404()
        if request.method == "POST":
            new_name = request.form["name"]
            if Category.query.filter_by(name=new_name, user_id=current_user.id).first() and new_name != category.name:
                flash("Categoria com este nome já existe.", "danger")
                return redirect(url_for("edit_category", category_id=category.id))
            category.name = new_name
            db.session.commit()
            flash("Categoria atualizada com sucesso!", "success")
            return redirect(url_for("categories"))
        return render_template("edit_category.html", category=category)

    @app.route("/delete_category/<int:category_id>", methods=["POST"])
    @login_required
    def delete_category(category_id):
        category = Category.query.filter_by(id=category_id, user_id=current_user.id).first_or_404()
        if category.transactions: # Business rule: Cannot delete category with transactions
            flash("Não é possível deletar uma categoria que possui transações associadas.", "danger")
            return redirect(url_for("categories"))
        db.session.delete(category)
        db.session.commit()
        flash("Categoria deletada com sucesso!", "success")
        return redirect(url_for("categories"))

    # Transaction Routes
    @app.route("/transactions")
    @login_required
    def transactions():
        transactions = Transaction.query.filter_by(user_id=current_user.id).order_by(Transaction.date.desc()).all()
        return render_template("transactions.html", transactions=transactions)

    @app.route("/add_transaction", methods=["GET", "POST"])
    @login_required
    def add_transaction():
        accounts = Account.query.filter_by(user_id=current_user.id).all()
        categories = Category.query.filter_by(user_id=current_user.id).all()

        if not accounts:
            flash("Você precisa ter pelo menos uma conta para adicionar transações.", "warning")
            return redirect(url_for("add_account"))
        if not categories:
            flash("Você precisa ter pelo menos uma categoria para adicionar transações.", "warning")
            return redirect(url_for("add_category"))

        if request.method == "POST":
            description = request.form["description"]
            amount = float(request.form["amount"])
            type = request.form["type"]
            account_id = int(request.form["account_id"])
            category_id = int(request.form["category_id"])
            
            if amount <= 0:
                flash("O valor da transação deve ser positivo.", "danger")
                return redirect(url_for("add_transaction"))
            
            account = Account.query.filter_by(id=account_id, user_id=current_user.id).first_or_404()
            category = Category.query.filter_by(id=category_id, user_id=current_user.id).first_or_404()

            new_transaction = Transaction(description=description, amount=amount, type=type,
                                          user_id=current_user.id, account_id=account.id, category_id=category.id)
            db.session.add(new_transaction)
            
            # Update account balance
            if type == 'income':
                account.balance += amount
            elif type == 'expense':
                account.balance -= amount

            db.session.commit()
            flash("Transação adicionada com sucesso!", "success")
            return redirect(url_for("transactions"))
        
        return render_template("add_transaction.html", accounts=accounts, categories=categories)

    @app.route("/edit_transaction/<int:transaction_id>", methods=["GET", "POST"])
    @login_required
    def edit_transaction(transaction_id):
        transaction = Transaction.query.filter_by(id=transaction_id, user_id=current_user.id).first_or_404()
        accounts = Account.query.filter_by(user_id=current_user.id).all()
        categories = Category.query.filter_by(user_id=current_user.id).all()

        if request.method == "POST":
            old_amount = transaction.amount
            old_type = transaction.type
            old_account_id = transaction.account_id

            transaction.description = request.form["description"]
            transaction.amount = float(request.form["amount"])
            transaction.type = request.form["type"]
            transaction.account_id = int(request.form["account_id"])
            transaction.category_id = int(request.form["category_id"])

            if transaction.amount <= 0:
                flash("O valor da transação deve ser positivo.", "danger")
                return redirect(url_for("edit_transaction", transaction_id=transaction.id))

            # Update account balance based on changes
            old_account = Account.query.get(old_account_id)
            new_account = Account.query.get(transaction.account_id)

            if old_type == 'income':
                old_account.balance -= old_amount
            elif old_type == 'expense':
                old_account.balance += old_amount
            
            if transaction.type == 'income':
                new_account.balance += transaction.amount
            elif transaction.type == 'expense':
                new_account.balance -= transaction.amount

            db.session.commit()
            flash("Transação atualizada com sucesso!", "success")
            return redirect(url_for("transactions"))
        
        return render_template("edit_transaction.html", transaction=transaction, accounts=accounts, categories=categories)

    @app.route("/delete_transaction/<int:transaction_id>", methods=["POST"])
    @login_required
    def delete_transaction(transaction_id):
        transaction = Transaction.query.filter_by(id=transaction_id, user_id=current_user.id).first_or_404()
        
        # Revert account balance
        account = Account.query.get(transaction.account_id)
        if transaction.type == 'income':
            account.balance -= transaction.amount
        elif transaction.type == 'expense':
            account.balance += transaction.amount

        db.session.delete(transaction)
        db.session.commit()
        flash("Transação deletada com sucesso!", "success")
        return redirect(url_for("transactions"))
