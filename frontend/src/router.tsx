import { createBrowserRouter } from "react-router-dom";
import Upload from "@/pages/Upload";
import JobPipeline from "@/pages/JobPipeline";
import Results from "@/pages/Results";
import Chat from "@/pages/Chat";
import Evaluation from "@/pages/Evaluation";
import History from "@/pages/History";
import App from "@/App";

export const router = createBrowserRouter([
  {
    path: "/",
    element: <App />,
    children: [
      { index: true, element: <Upload /> },
      { path: "jobs/:id", element: <JobPipeline /> },
      { path: "jobs/:id/results", element: <Results /> },
      { path: "jobs/:id/chat", element: <Chat /> },
      { path: "evaluation", element: <Evaluation /> },
      { path: "history", element: <History /> },
    ],
  },
]);
