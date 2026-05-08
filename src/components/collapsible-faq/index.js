import React, { useState } from "react";
import "./styles.css";
import faqList from "../../data/faqList";

const classes = "flex justify-content-between align-items-center";

function Faqs() {
  const [faqs, setFaqs] = useState(faqList);
  const [openId, setOpenId] = useState(null);
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");

  const handleToggle = (id) => {
    setOpenId(openId === id ? null : id);
  };

  const handleDelete = (id) => {
    setFaqs(faqs.filter((faq) => faq.id !== id));
    if (openId === id) setOpenId(null);
  };

  const handleAdd = () => {
    if (!question.trim() || !answer.trim()) {
      alert("Please add both question and answer");
      return;
    }
    setFaqs([...faqs, { id: Date.now(), question, answer }]);
    setQuestion("");
    setAnswer("");
    setOpenId(null);
  };

  return (
    <>
      <div className="flex justify-content-center mt-75 w-100 h-50">
        <div className="w-50" data-testid="faq-list">
          {faqs.map((faq) => (
            <div key={faq.id} className="item my-10">
              <div
                className={`ques ${classes} pa-15 mb-3`}
                onClick={() => handleToggle(faq.id)}
              >
                <h4 className="flex align-items-center my-2">{faq.question}</h4>
                <span>{openId === faq.id ? "-" : "+"}</span>
              </div>
              <div className={`${openId === faq.id ? "open" : "closed"} ${classes}`}>
                <p className="my-0">{faq.answer}</p>
                <div className={classes}>
                  <button
                    className="danger small"
                    onClick={() => handleDelete(faq.id)}
                  >
                    Delete
                  </button>
                </div>
              </div>
            </div>
          ))}
          <div className={classes}>
            <div>
              <textarea
                className="ma-8 w-100"
                placeholder="Enter the question"
                data-testid="add-question"
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
              />
              <textarea
                className="ma-8 w-100"
                placeholder="Enter the answer"
                data-testid="add-answer"
                value={answer}
                onChange={(e) => setAnswer(e.target.value)}
              />
            </div>
            <button data-testid="add-faq-button" onClick={handleAdd}>
              Add
            </button>
          </div>
        </div>
      </div>
    </>
  );
}

export default Faqs;
