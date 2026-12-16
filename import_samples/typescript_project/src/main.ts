interface Plan { name: string; price: number; features: string[]; }
const plans: Plan[] = [{name:"Starter",price:9,features:["1 project","Email support"]},{name:"Pro",price:29,features:["10 projects","Priority support","Analytics"]},{name:"Team",price:79,features:["Unlimited","SSO","Audit log"]}];
const root = document.getElementById("app") as HTMLElement;
const h = document.createElement("h1"); h.textContent = "Pricing built with TypeScript"; root.appendChild(h);
const row = document.createElement("div"); row.className = "row"; root.appendChild(row);
plans.forEach((p: Plan, i: number) => {
  const card = document.createElement("div"); card.className = "card" + (i === 1 ? " hot" : "");
  card.innerHTML = `<h2>${p.name}</h2><div class="price">$${p.price}<span>/mo</span></div><ul>${p.features.map(f => `<li>${f}</li>`).join("")}</ul><button>Choose ${p.name}</button>`;
  row.appendChild(card);
});
