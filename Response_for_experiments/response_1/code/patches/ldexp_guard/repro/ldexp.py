import sys, torch
print(torch.__version__, torch.version.cuda, torch.cuda.get_device_name(1))
x = torch.ones(1024, 32, dtype=torch.bfloat16, device="cuda:1")
e = torch.full((1024, 1), 3, dtype=torch.int32, device="cuda:1")
torch.cuda.set_device(0)                       # current device differs from the tensors' device
case = sys.argv[1]
if case == "out":
    torch.ldexp(x, e, out=x)
elif case == "plain":
    x = torch.ldexp(x, e)
elif case == "guarded":
    with torch.cuda.device(1):
        torch.ldexp(x, e, out=x)
torch.cuda.synchronize(1)
print(case, "ok", float(x.float().mean()))
