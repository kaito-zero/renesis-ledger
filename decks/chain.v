module chain(a,b,c,d,e,f,g,h,y);
input a,b,c,d,e,f,g,h; output y;
wire w1,w2,w3,w4,w5,w6;
assign w1 = a ^ b; assign w2 = c ^ d; assign w3 = e ^ f; assign w4 = g ^ h;
assign w5 = w1 & w2; assign w6 = w3 | w4;
assign y = w5 ^ w6;
endmodule
