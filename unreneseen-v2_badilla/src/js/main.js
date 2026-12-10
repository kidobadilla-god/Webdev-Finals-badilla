// main.js - all the javascript for Unreneseen (version 3: talks to the FastAPI backend)
// The token (JWT) is kept in sessionStorage, so closing the tab logs you out.

// which page are we on? (set in the <body> tag of each html file)
var page = document.body.dataset.page;
var prefix = (page == "index") ? "" : "../";   // to reach the root folder from pages/
var user = null;                                 // the logged in user (filled in by start())

// ---------- talking to the API ----------

// sends a request to /api/..., adds the JWT, and throws an Error with a readable message
async function api(path, options) {
  options = options || {};
  options.headers = options.headers || {};
  var token = sessionStorage.getItem("token");
  if (token) {
    options.headers["Authorization"] = "Bearer " + token;
  }
  if (typeof options.body == "string") {
    options.headers["Content-Type"] = "application/json";
  }

  var res = await fetch("/api" + path, options);
  var data = null;
  if (res.status != 204) {
    data = await res.json().catch(function () { return null; });
  }

  if (res.status == 401 && token) {
    // token expired or not valid anymore
    sessionStorage.removeItem("token");
    window.location.href = prefix + "pages/login.html";
    throw new Error("Please log in again.");
  }
  if (!res.ok) {
    var message = data && data.detail;
    if (Array.isArray(message)) {
      message = message[0].msg;   // validation errors come as a list
    }
    throw new Error(message || "Something went wrong.");
  }
  return data;
}

// logs in with the form-data format that OAuth2 expects, and keeps the token
async function doLogin(username, password) {
  var body = new URLSearchParams();
  body.append("username", username);
  body.append("password", password);
  var data = await api("/auth/login", { method: "POST", body: body });
  sessionStorage.setItem("token", data.access_token);
}

// ---------- helpers ----------

// stops people from putting html in their posts
function safe(text) {
  var div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}

function logout() {
  sessionStorage.removeItem("token");
  window.location.href = prefix + "index.html";
}

function showError(message) {
  var error = document.getElementById("error");
  if (error) {
    error.textContent = message;
  } else {
    alert(message);
  }
}

// ---------- signup page ----------

function setupSignup() {
  document.getElementById("signupForm").onsubmit = async function (e) {
    e.preventDefault();
    var username = document.getElementById("username").value.trim().toLowerCase();
    var displayName = document.getElementById("displayName").value.trim();
    var password = document.getElementById("password").value;
    var confirm = document.getElementById("confirm").value;

    if (username.length < 3) {
      showError("Username must be at least 3 characters.");
    } else if (password.length < 8) {
      showError("Password must be at least 8 characters.");
    } else if (password != confirm) {
      showError("Passwords do not match.");
    } else {
      try {
        await api("/auth/signup", {
          method: "POST",
          body: JSON.stringify({ username: username, display_name: displayName, password: password })
        });
        await doLogin(username, password);
        window.location.href = "feed.html";
      } catch (err) {
        showError(err.message);
      }
    }
  };
}

// ---------- login page ----------

function setupLogin() {
  document.getElementById("loginForm").onsubmit = async function (e) {
    e.preventDefault();
    var username = document.getElementById("username").value.trim().toLowerCase();
    var password = document.getElementById("password").value;
    try {
      await doLogin(username, password);
      window.location.href = "feed.html";
    } catch (err) {
      showError(err.message);
    }
  };
}

// ---------- feed page ----------

async function showPosts() {
  var posts = await api("/posts");
  var html = "";

  for (var i = 0; i < posts.length; i++) {
    var p = posts[i];
    html += '<div class="box">';
    html += "<b>" + safe(p.name) + "</b> (@" + safe(p.by) + ")";
    html += "<p>" + safe(p.text) + "</p>";
    html += '<button onclick="likePost(' + p.id + ')">' + (p.liked_by_me ? "Unlike" : "Like") + " (" + p.likes + ")</button> ";
    if (p.can_delete) {
      html += '<button onclick="deletePost(' + p.id + ')">Delete</button>';
    }
    html += "</div>";
  }

  if (posts.length == 0) {
    html = "<p>No posts yet. Be the first!</p>";
  }
  document.getElementById("posts").innerHTML = html;
}

async function likePost(id) {
  try {
    await api("/posts/" + id + "/like", { method: "POST" });
    showPosts();
  } catch (err) {
    alert(err.message);
  }
}

async function deletePost(id) {
  try {
    await api("/posts/" + id, { method: "DELETE" });
    showPosts();
  } catch (err) {
    alert(err.message);
  }
}

function setupFeed() {
  document.getElementById("postForm").onsubmit = async function (e) {
    e.preventDefault();
    var box = document.getElementById("postText");
    var text = box.value.trim();
    if (text == "") {
      return;
    }
    try {
      await api("/posts", { method: "POST", body: JSON.stringify({ text: text }) });
      box.value = "";
      showPosts();
    } catch (err) {
      alert(err.message);
    }
  };
  showPosts();
}

// ---------- profile page ----------

function setupProfile() {
  document.getElementById("showName").textContent = user.name;
  document.getElementById("showUser").textContent = "@" + user.username;
  document.getElementById("showBio").textContent = user.bio || "No bio yet.";
  document.getElementById("nameInput").value = user.name;
  document.getElementById("bioInput").value = user.bio;
  document.getElementById("postCount").textContent = user.post_count;

  document.getElementById("profileForm").onsubmit = async function (e) {
    e.preventDefault();
    try {
      await api("/users/me", {
        method: "PUT",
        body: JSON.stringify({
          name: document.getElementById("nameInput").value.trim() || user.username,
          bio: document.getElementById("bioInput").value.trim()
        })
      });
      window.location.reload(); // reload to show the new info
    } catch (err) {
      alert(err.message);
    }
  };
}

// ---------- privacy page ----------

function setupPrivacy() {
  document.getElementById("deleteBtn").onclick = async function () {
    if (confirm("Delete your account and all your posts? This can't be undone.")) {
      try {
        await api("/users/me", { method: "DELETE" });
        logout();
      } catch (err) {
        alert(err.message);
      }
    }
  };
}

// ---------- start ----------

async function start() {
  // show the logout link if there is one on the page
  var logoutLink = document.getElementById("logout");
  if (logoutLink) {
    logoutLink.onclick = function (e) {
      e.preventDefault();
      logout();
    };
  }

  // who is logged in? ask the server (it checks the token)
  if (sessionStorage.getItem("token")) {
    try {
      user = await api("/users/me");
    } catch (err) {
      user = null;
    }
  }

  var needsLogin = ["feed", "profile", "privacy"];
  if (needsLogin.includes(page) && user == null) {
    window.location.href = prefix + "pages/login.html"; // not logged in, go to login
    return;
  }

  if (page == "signup") { setupSignup(); }
  if (page == "login") { setupLogin(); }
  if (page == "feed") { setupFeed(); }
  if (page == "profile") { setupProfile(); }
  if (page == "privacy") { setupPrivacy(); }
}

start();
