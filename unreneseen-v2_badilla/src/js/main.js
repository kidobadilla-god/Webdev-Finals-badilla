// main.js - all the javascript for Unreneseen
// Everything is saved in the browser (localStorage). Nothing is sent anywhere.

// which page are we on? (set in the <body> tag of each html file)
var page = document.body.dataset.page;

// ---------- saving and loading ----------

function getUsers() {
  return JSON.parse(localStorage.getItem("users")) || {};
}

function saveUsers(users) {
  localStorage.setItem("users", JSON.stringify(users));
}

function getPosts() {
  return JSON.parse(localStorage.getItem("posts")) || [];
}

function savePosts(posts) {
  localStorage.setItem("posts", JSON.stringify(posts));
}

// the logged in user is kept in sessionStorage (gone when tab closes)
function getCurrentUser() {
  var name = sessionStorage.getItem("currentUser");
  if (name == null) {
    return null;
  }
  return getUsers()[name] || null;
}

// ---------- helpers ----------

// turns the password into a hash so we don't store the real password
// (this is NOT super secure, it's just for the prototype)
async function hashPassword(password) {
  var data = new TextEncoder().encode(password);
  var buffer = await crypto.subtle.digest("SHA-256", data);
  var bytes = Array.from(new Uint8Array(buffer));
  return bytes.map(function (b) { return b.toString(16).padStart(2, "0"); }).join("");
}

// stops people from putting html in their posts
function safe(text) {
  var div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}

function logout() {
  sessionStorage.removeItem("currentUser");
  window.location.href = (page == "index" ? "" : "../") + "index.html";
}

// ---------- check login ----------

var user = getCurrentUser();
var needsLogin = ["feed", "profile", "privacy"];

if (needsLogin.includes(page) && user == null) {
  window.location.href = "login.html"; // not logged in, go to login
}

// show the logout link if there is one on the page
var logoutLink = document.getElementById("logout");
if (logoutLink) {
  logoutLink.onclick = function (e) {
    e.preventDefault();
    logout();
  };
}

// ---------- signup page ----------

if (page == "signup") {
  document.getElementById("signupForm").onsubmit = async function (e) {
    e.preventDefault();
    var username = document.getElementById("username").value.trim().toLowerCase();
    var displayName = document.getElementById("displayName").value.trim();
    var password = document.getElementById("password").value;
    var confirm = document.getElementById("confirm").value;
    var error = document.getElementById("error");
    var users = getUsers();

    if (username.length < 3) {
      error.textContent = "Username must be at least 3 characters.";
    } else if (password.length < 8) {
      error.textContent = "Password must be at least 8 characters.";
    } else if (password != confirm) {
      error.textContent = "Passwords do not match.";
    } else if (users[username]) {
      error.textContent = "That username is already taken.";
    } else {
      users[username] = {
        username: username,
        name: displayName || username,
        bio: "",
        password: await hashPassword(password)
      };
      saveUsers(users);
      sessionStorage.setItem("currentUser", username);
      window.location.href = "feed.html";
    }
  };
}

// ---------- login page ----------

if (page == "login") {
  document.getElementById("loginForm").onsubmit = async function (e) {
    e.preventDefault();
    var username = document.getElementById("username").value.trim().toLowerCase();
    var password = document.getElementById("password").value;
    var found = getUsers()[username];

    if (found && found.password == await hashPassword(password)) {
      sessionStorage.setItem("currentUser", username);
      window.location.href = "feed.html";
    } else {
      document.getElementById("error").textContent = "Wrong username or password.";
    }
  };
}

// ---------- feed page ----------

function showPosts() {
  var posts = getPosts();
  var html = "";

  for (var i = 0; i < posts.length; i++) {
    var p = posts[i];
    html += '<div class="box">';
    html += "<b>" + safe(p.name) + "</b> (@" + safe(p.by) + ")";
    html += "<p>" + safe(p.text) + "</p>";
    html += '<button onclick="likePost(' + i + ')">Like (' + p.likes + ")</button> ";
    if (p.by == user.username) {
      html += '<button onclick="deletePost(' + i + ')">Delete</button>';
    }
    html += "</div>";
  }

  if (posts.length == 0) {
    html = "<p>No posts yet. Be the first!</p>";
  }
  document.getElementById("posts").innerHTML = html;
}

function likePost(i) {
  var posts = getPosts();
  posts[i].likes = posts[i].likes + 1;
  savePosts(posts);
  showPosts();
}

function deletePost(i) {
  var posts = getPosts();
  posts.splice(i, 1);
  savePosts(posts);
  showPosts();
}

if (page == "feed" && user) {
  document.getElementById("postForm").onsubmit = function (e) {
    e.preventDefault();
    var box = document.getElementById("postText");
    var text = box.value.trim();
    if (text == "") {
      return;
    }
    var posts = getPosts();
    posts.unshift({ by: user.username, name: user.name, text: text, likes: 0 }); // unshift = put at top
    savePosts(posts);
    box.value = "";
    showPosts();
  };
  showPosts();
}

// ---------- profile page ----------

if (page == "profile" && user) {
  document.getElementById("showName").textContent = user.name;
  document.getElementById("showUser").textContent = "@" + user.username;
  document.getElementById("showBio").textContent = user.bio || "No bio yet.";
  document.getElementById("nameInput").value = user.name;
  document.getElementById("bioInput").value = user.bio;

  // count this user's posts
  var count = 0;
  getPosts().forEach(function (p) {
    if (p.by == user.username) {
      count++;
    }
  });
  document.getElementById("postCount").textContent = count;

  document.getElementById("profileForm").onsubmit = function (e) {
    e.preventDefault();
    var users = getUsers();
    users[user.username].name = document.getElementById("nameInput").value.trim() || user.username;
    users[user.username].bio = document.getElementById("bioInput").value.trim();
    saveUsers(users);
    window.location.reload(); // reload to show the new info
  };
}

// ---------- privacy page ----------

if (page == "privacy" && user) {
  document.getElementById("deleteBtn").onclick = function () {
    if (confirm("Delete your account and all your posts? This can't be undone.")) {
      var users = getUsers();
      delete users[user.username];
      saveUsers(users);
      // keep only the posts that are NOT from this user
      var kept = getPosts().filter(function (p) {
        return p.by != user.username;
      });
      savePosts(kept);
      logout();
    }
  };
}
