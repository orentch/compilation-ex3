package ast;

import types.*;

public class AstExpNil extends AstExp
{
	public AstExpNil()
	{
		serialNumber = AstNodeSerialNumber.getFresh();
	}

	@Override
	public Type semantMe()
	{
		return TypeNil.getInstance();
	}
}