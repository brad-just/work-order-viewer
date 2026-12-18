from functools import wraps

from flask import (
    Blueprint,
    abort,
    current_app,
    redirect,
    render_template,
    request,
    send_from_directory,
    session,
    url_for,
)

from .forms import DepartmentForm
from .models import COLUMNS
from .services.orders import list_orders

bp = Blueprint("main", __name__)


def department_required(view):
    """Demo-only gate: a department must be chosen. This is NOT real authentication."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("department"):
            return redirect(url_for("main.login"))
        return view(*args, **kwargs)
    return wrapped


@bp.get("/health")
def health():
    return {"status": "ok"}


@bp.route("/login", methods=["GET", "POST"])
def login():
    form = DepartmentForm()
    if form.validate_on_submit():
        session["department"] = form.department.data
        return redirect(url_for("main.index"))
    return render_template("login.html", form=form, department=None)


@bp.get("/logout")
def logout():
    session.clear()
    return redirect(url_for("main.login"))


@bp.get("/")
@department_required
def index():
    sort = request.args.get("sort", "due_date")
    direction = "desc" if request.args.get("dir") == "desc" else "asc"
    orders = list_orders(session["department"], sort, direction)
    return render_template(
        "index.html", orders=orders, columns=COLUMNS, sort=sort, direction=direction,
        department=session["department"],
    )


@bp.get("/pdf/<item_id>")
@department_required
def pdf(item_id):
    """Serve the drawing for an item, or a placeholder if none exists."""
    pdf_dir = current_app.config["PDF_DIR"]
    # send_from_directory rejects path traversal; item ids are also restricted.
    if not item_id.replace("-", "").isalnum():
        abort(404)
    name = f"{item_id}.pdf"
    if not (pdf_dir / name).is_file():
        name = "placeholder.pdf"
    return send_from_directory(pdf_dir, name, mimetype="application/pdf")
