import { useState } from "react";
import Login from "../components/Login";
// import Register from "../components/Register";

function Auth() {
  // const [isLogin, setIsLogin] = useState(true);

  return (
    <div className="min-h-screen flex items-center justify-center">
      <div>
        {/* <button onClick={() => setIsLogin(true)} className="mr-2 btn">Login</button>
        <button onClick={() => setIsLogin(false)} className="btn">Register</button> */}
        <Login />
      </div>
    </div>
  );
}

export default Auth;
